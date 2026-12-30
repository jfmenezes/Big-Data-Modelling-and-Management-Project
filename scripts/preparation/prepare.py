import os
from getpass import getpass
from pathlib import Path
if not __debug__:
    raise RuntimeError('Assertions must be enabled for validation.')
repo=Path(__file__).resolve().parents[2]
root=Path(os.environ.get('BDMM_DATA_ROOT', repo.parent.parent if (repo.parent.parent/'BDMM_Reorganized').is_dir() else repo/'data/local')).expanduser()
uri=os.getenv('FOOTBALL_URI','bolt://127.0.0.1:17687')
stage=repo/'data/generated'
stage.mkdir(parents=True,exist_ok=True)
import pandas as pd, re,unicodedata,json,hashlib
out=stage

src=root/'BDMM_Reorganized'
def read(file,cols):
 return pd.read_csv(file,usecols=cols.split(),low_memory=False)
def sal(name,cols):
 return read(next((src/'external_salimmt').rglob(name+'.csv')),cols)
def norm(s):
 return re.sub('[^a-z]','',unicodedata.normalize('NFKD',str(s)).lower())
def save(df,name):
 assert len(df)
 df.to_json(out/(name+'.json'),orient='records',double_precision=12)
 print(name,len(df))
p=read(src/'external_enrichment_refinement_review/dob_consistent_candidates.csv','player_id dob proposed_key').merge(read(src/'graph_design_review/proposed_player_mapping.csv','player_id proposed_key raw_name'),validate='1:1')
c=read(src/'graph_design_review/proposed_club_mapping.csv','club_id proposed_key raw_name')
c=c[c.proposed_key.eq('club:'+c.club_id.astype(str))].copy()
clubs=c.drop_duplicates('club_id').set_index('club_id').proposed_key
f=read(root/'External Data/male_players.csv','player_id short_name long_name dob update_as_of club_team_id club_name club_joined_date club_contract_valid_until_year club_loaned_from value_eur wage_eur overall potential age').rename(columns={'player_id':'fid','update_as_of':'snapshot','club_contract_valid_until_year':'expiry','club_team_id':'team'})
f=f[f.snapshot.isin(['2014-09-18','2015-09-21','2016-09-20'])&f.team.notna()].copy()
assert not f.duplicated(['fid','snapshot']).any()
f['key']=f.snapshot+':'+f.fid.astype(str)
f['team']=f.team.astype(int)
f['expiry']=f.expiry.where(f.expiry.between(f.snapshot.str[:4].astype(int),2030)).astype('Int64')
f['club_joined_date']=f.club_joined_date.where(f.club_joined_date.le(f.snapshot))
from neo4j import GraphDatabase
with GraphDatabase.driver(uri,auth=('neo4j',os.getenv('FOOTBALL_PASSWORD') or getpass('Football password: '))) as d,d.session(database='neo4j') as session:
 live=dict(session.run("MATCH (p:PlayerClean) RETURN p.player_key,toString(p.external_birth_date)").values())
def checked(df):
 return df[df.proposed_key.map(live).eq(df.dob)].copy()
p['n']=p.raw_name.map(norm)
p=p[p.n.str.len().ge(3)&~p.duplicated(['n','dob'],keep=False)]
links=pd.concat([f.assign(n=f[k].map(norm)).merge(p,on=['n','dob'])[['fid','player_id','proposed_key']] for k in ['short_name','long_name']]).drop_duplicates()
links=links[~links.duplicated('fid',False)&~links.duplicated('player_id',False)]
links=links[links.proposed_key.isin(checked(p).proposed_key)]
links=links[links.fid.isin(f.groupby('fid').dob.nunique().loc[lambda n:n==1].index)]
f=f.merge(links,how='left',on='fid')
assert len(checked(f))==f.proposed_key.notna().sum()
assert (f.loc[f.proposed_key.notna(),'proposed_key'].map(live)==f.loc[f.proposed_key.notna(),'dob']).all()
print('players',len(links))
line=read(src/'external_data/game_lineups.csv','player_id club_id date')
line=line[line.player_id.isin(links.player_id)&line.club_id.isin(clubs.index)]
votes=[]
for date,group in f.groupby('snapshot'):
 dt=pd.Timestamp(date)
 subset=line[line.date.between(str((dt-pd.Timedelta(days=20)).date()),str((dt+pd.Timedelta(days=45)).date()))].drop(columns='date').drop_duplicates()
 subset=subset[~subset.duplicated('player_id',False)]
 v=group.merge(subset,on='player_id').groupby(['team','club_id']).size().reset_index(name='votes')
 v['support']=v.votes/v.groupby('team').votes.transform('sum')
 v=v[(v.votes>=5)&(v.support>=.85)]
 votes.append(v[~v.duplicated('club_id',False)].assign(snapshot=date))
v=pd.concat(votes)
v=v[v.groupby('team').club_id.transform('nunique')==1]
f=f.merge(v,on=['snapshot','team'],how='left',validate='m:1')
f['club_key']=f.club_id.map(clubs)
print('team snapshots',len(v),'matched players at matched clubs',f.dropna(subset=['proposed_key','club_key']).shape[0])
f['player_id']=f.player_id.astype('Int64')
f.drop(columns=['club_id'],inplace=True)
save(f,'fifa')
y=sal('team_children','parent_team_id parent_team_name child_team_id child_team_name _last_modified_at')
y=y[(y.parent_team_id!=y.child_team_id)&y.child_team_name.str.contains(r'\bU[- ]?1[5-9]\b',case=False,na=False)].drop_duplicates(['parent_team_id','child_team_id'])
y=y[~y.duplicated('child_team_id',False)&y.parent_team_id.isin(clubs.index)].copy()
y['parent_key']=y.parent_team_id.map(clubs)
y['child_key']=y.child_team_id.map(clubs)
y['key']=y.child_team_id.astype(str)
s=sal('player_performances','player_id season_name team_id nb_on_pitch')
s=s[s.season_name.str.fullmatch('10/11|11/12|12/13|13/14|14/15|15/16|16/17',na=False)&(s.nb_on_pitch>0)]
s=s.merge(read(src/'external_enrichment_refinement_review/dob_consistent_candidates.csv','player_id dob proposed_key'),on='player_id')
s=checked(s)
s['yr']=2000+s.season_name.str[:2].astype(int)
j=s.merge(y,left_on='team_id',right_on='child_team_id')
j=j[(j.yr-j.dob.str[:4].astype(int)).between(13,20)]
j=j[['proposed_key','key','season_name','yr','parent_key']].drop_duplicates()
sen=s.assign(parent_key=s.team_id.map(clubs)).groupby(['proposed_key','parent_key']).yr.unique()
j['later_parent_season']=[min((int(a) for a in sen.get((r.proposed_key,r.parent_key),[]) if a>r.yr),default=None) for r in j.itertuples()]
j['later_parent_season']=j.later_parent_season.astype('Int64')
print('youth players',j.proposed_key.nunique(),'later',j.dropna().proposed_key.nunique())
save(y[y.key.isin(j.key)],'teams')
save(j,'youth')

rates=read(root/'Football_Neo4j/TaskB/ecb.csv','KEY TIME_PERIOD OBS_VALUE OBS_STATUS')
assert rates.KEY.eq('EXR.D.GBP.EUR.SP00.A').all() and rates.OBS_STATUS.isin(['A','H']).all()
assert rates.loc[rates.OBS_STATUS=='H','OBS_VALUE'].isna().all()
rates=rates[rates.OBS_STATUS=='A']
assert rates.TIME_PERIOD.is_unique and rates.OBS_VALUE.between(.5,1.3).all()
rates=rates.sort_values('TIME_PERIOD')
assert pd.to_datetime(rates.TIME_PERIOD).diff().dt.days.max()<=5
assert rates.TIME_PERIOD.min()<'2010-01-01' and rates.TIME_PERIOD.max()>='2017-08-25'
print('rate range',rates.TIME_PERIOD.min(),rates.TIME_PERIOD.max())
save(rates.rename(columns={'TIME_PERIOD':'key','OBS_VALUE':'gbp_per_eur'}),'rates')
