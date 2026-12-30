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
import json,bisect,datetime,decimal,sys
from neo4j import GraphDatabase
base=stage

def rows(n):return json.loads((base/(n+'.json')).read_text())
f,y,j,r=map(rows,['fifa','teams','youth','rates'])
day=datetime.date.fromisoformat
rates={a['key']:a['gbp_per_eur'] for a in r}
dates=sorted(rates)
D=decimal.Decimal
def batches(tx,q,data):
 total=0
 for i in range(0,len(data),1000):
  a=data[i:i+1000]
  n=tx.run('UNWIND $rows AS row '+q+' RETURN count(*) AS n',rows=a).single(strict=True)['n']
  assert n==len(a),(n,len(a),q)
  total+=n
 print(total,q[:60])
with GraphDatabase.driver(uri,auth=('neo4j',os.getenv('FOOTBALL_PASSWORD') or getpass('Football password: '))) as d,d.session(database='neo4j') as s:
 def scalar(q):return s.run(q).single(strict=True)[0]
 assert scalar("MATCH (b:BDMMEnrichmentBuild {status:'validated'}) RETURN b.build_id")=='4112e5108511bf7eca1098dc02f0974aa091df744cbd48731335b4d01f9089d3'
 fees=s.run("MATCH (t:TransferClean) WHERE t.fee_currency='GBP' AND t.fee_amount>0 AND t.fee_status='priced_transfer_candidate' RETURN t.transfer_id AS id,toString(t.date_utc) AS dt,t.fee_amount AS amount").data()
 assert len(fees)==11962,len(fees)
 for a in fees:
  k=dates[bisect.bisect_right(dates,a['dt'])-1]
  lag=(day(a['dt'])-day(k)).days
  assert 0<=lag<=4
  a.update(key=k,lag=lag,eur=float((D(str(a['amount']))/D(str(rates[k]))).quantize(D('.01'),rounding=decimal.ROUND_HALF_UP)))
 print('fees',len(fees),'prior rate',sum(a['lag']>0 for a in fees))
 expected={'FifaSnapshot':len(f),'AcademyTeam':len(y),'EcbRate':len(r)}
 if '--apply' in sys.argv:
  assert scalar('MATCH (n:BDMMTaskB) RETURN count(n)')==0
  for label in expected:
   assert scalar(f'MATCH (n:{label}) RETURN count(n)')==0
   s.run(f'CREATE CONSTRAINT taskb_{label} IF NOT EXISTS FOR (n:{label}) REQUIRE n.key IS UNIQUE').consume()
  s.run('CALL db.awaitIndexes(120)').consume()
  with s.begin_transaction() as tx:
   batches(tx,"CREATE (n:BDMMTaskB:FifaSnapshot) SET n=row,n.as_of=date(row.snapshot)",f)
   batches(tx,"MATCH (n:FifaSnapshot {key:row.key}), (p:PlayerClean {player_key:row.proposed_key}) WHERE toString(p.external_birth_date)=row.dob CREATE (n)-[:FIFA_MATCH]->(p)",[a for a in f if a['proposed_key']])
   batches(tx,"MATCH (n:FifaSnapshot {key:row.key}), (c:ClubClean {club_key:row.club_key}) CREATE (n)-[:FIFA_SQUAD_AT]->(c)",[a for a in f if a['club_key']])
   batches(tx,"MATCH (c:ClubClean {club_key:row.parent_key}) CREATE (c)-[:ACADEMY_AFFILIATION]->(n:BDMMTaskB:AcademyTeam) SET n=row",y)
   batches(tx,"MATCH (n:AcademyTeam {key:row.key}), (c:ClubClean {club_key:row.child_key}) CREATE (n)-[:YOUTH_CLUB_MATCH]->(c)",[a for a in y if a['child_key']])
   batches(tx,"MATCH (n:AcademyTeam {key:row.key}), (p:PlayerClean {player_key:row.proposed_key}) CREATE (p)-[e:YOUTH_APPEARANCE]->(n) SET e.season=row.season_name,e.later_parent_season=row.later_parent_season",j)
   batches(tx,"CREATE (n:BDMMTaskB:EcbRate) SET n=row,n.rate_date=date(row.key)",r)
   batches(tx,"MATCH (t:TransferClean {transfer_id:row.id}), (n:EcbRate {key:row.key}) CREATE (t)-[e:ECB_CONVERSION]->(n) SET e.fee_eur=row.eur,e.lag_days=row.lag",fees)
   tx.commit()
 for label,n in expected.items():
  assert scalar(f'MATCH (n:BDMMTaskB:{label}) RETURN count(*)')==n
 for edge,n in [('FIFA_MATCH',sum(bool(a['proposed_key']) for a in f)),('FIFA_SQUAD_AT',sum(bool(a['club_key']) for a in f)),('ACADEMY_AFFILIATION',len(y)),('YOUTH_APPEARANCE',len(j)),('YOUTH_CLUB_MATCH',sum(bool(a['child_key']) for a in y)),('ECB_CONVERSION',len(fees))]:
  actual=scalar(f'MATCH ()-[:{edge}]->() RETURN count(*)')
  print(edge,actual)
  assert actual==n
 assert scalar("MATCH (t:TransferClean)-[e:ECB_CONVERSION]->(n:EcbRate) WHERE n.rate_date>t.date_utc OR abs(t.fee_amount/n.gbp_per_eur-e.fee_eur)>0.005001 RETURN count(*)")==0
 print('verified')
