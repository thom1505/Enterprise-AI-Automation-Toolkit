"""Curated public metadata & small factual extracts; no full-text or microdata redistribution."""
import csv,json
from pathlib import Path
P=Path(__file__).parent/'data'
P.mkdir(exist_ok=True)
DAY='2026-12-19'
def dump(name,x): (P/name).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
countries=dict([('ATG','Antigua and Barbuda'),('BHS','The Bahamas'),('BRB','Barbados'),('BLZ','Belize'),('DMA','Dominica'),('GRD','Grenada'),('GUY','Guyana'),('HTI','Haiti'),('JAM','Jamaica'),('MSR','Montserrat'),('KNA','Saint Kitts and Nevis'),('LCA','Saint Lucia'),('VCT','Saint Vincent and the Grenadines'),('SUR','Suriname'),('TTO','Trinidad and Tobago')])
dimensions=['Population and demographics','Economic performance','Poverty and inequality','Employment and skills','Education and health','Gender and social inclusion','Migration and mobility','Water and food security','Climate and disaster vulnerability','Digital readiness and AI','Governance and institutional capacity','Development financing']
# All of the user's document families, including poverty-assessment subcomponents.
types=[
('CENSUS','Population and housing census',[1,6,7,8],1),('MICS','Multiple Indicator Cluster Survey',[3,5,6,8,10],1),('SLC','Survey of Living Conditions',[3,4,5,6,8],1),('HBS','Household Budget Survey',[2,3,6],1),('LFS','Labour Force Survey',[4,6],1),('CPA','Country Poverty Assessment',[3,6,11],1),('ABSTRACT','Statistical abstract',[1,2,4,5],1),('ACCOUNTS','National accounts',[2,12],1),('AGCENSUS','Agricultural census',[8,9],2),('DHS','Demographic and Health Survey',[1,5,6],2),('BUSINESS','Business establishment survey',[2,4,10],2),('TIMEUSE','Time use survey',[4,6],2),('VITAL','Vital statistics',[1,5],2),('ICT','Household and business ICT surveys',[10,6],2),('ENV','Environmental statistics',[8,9],2),
('PPA','Participatory poverty assessment',[3,6],2),('INSTITUTION','Institutional assessment',[11,3],2),('MACROSOCIAL','Macroeconomic and social assessment',[2,3,12],2),('POVMAP','Poverty and vulnerability mapping',[3,6,9],2),
('NDS','National development strategy',[11,2,12],1),('MTDP','Medium-term development plan',[11,12],1),('BUDGET','National budget / statement',[12,2],1),('PSIP','Public sector investment programme',[12,8,9],1),('CCA','UN Common Country Analysis',[3,6,11],1),('CIP','UN Country Implementation Plan',[11,12],2),('UNRESULT','UN country results report',[11,12],2),('UNDP','UNDP country programme document',[11,12],2),('SITAN','UNICEF situation analysis',[5,6,3],2),('VNR','Voluntary National Review',[11,6],2),('CDB','CDB country strategy paper',[12,11],2),('IDB','IDB country strategy',[12,11],2),('WB','World Bank country partnership framework',[12,11],2),('IMF','IMF Article IV consultation report',[2,12],2),('NAP','National adaptation plan',[9,8],2),('NDC','Nationally determined contribution',[9,12],2),('DIGITAL','National digital transformation strategy',[10,11],2),('GENDER','National gender policy',[6,11],2),('SOCIAL','National social protection strategy',[3,6,11],2),('DISASTER','National disaster risk assessment',[9,8],2),('MIGRATION','Migration report',[7,1],2),('MPI','Multidimensional poverty report',[3,6],2),('LAW','Legislation and institutional framework',[11,6],2)]
dump('countries.json',[dict(iso3=k,name=v,scope='CARICOM full member',wb_scope=k!='MSR') for k,v in countries.items()])
dump('dimensions.json',[dict(id=i+1,name=v) for i,v in enumerate(dimensions)])
dump('document_types.json',[dict(code=k,name=n,dimensions=d,priority='essential' if p==1 else 'high') for k,n,d,p in types])
R=[]
def add(id,c,t,title,pub,url,kind='portal',period=None,year=None,access='public link; reuse rights require review',note='',dims=None):
  dim=next((v[2] for v in types if v[0]==t),[]) if dims is None else dims
  R.append(dict(id=id,country=c,document_type=t,title=title,publisher=pub,url=url,kind=kind,reference_period=period,publication_year=year,dimensions=dim,verified_on=DAY,verification='official page or report located through web research; not an archived full document',access=access,notes=note))
# National entry points (each independently located; portals are not reports).
national=[
('ATG','National Bureau of Statistics','https://statistics.gov.ag/census/','CENSUS'),
('BHS','Bahamas National Statistical Institute','https://bnsistats.gov.bs/statistics/census-social-statistics','CENSUS'),
('BRB','Barbados Statistical Service','https://stats.gov.bb/census/','CENSUS'),
('BLZ','Statistical Institute of Belize','https://sib.org.bz/census/2022-census/','CENSUS'),
('DMA','Central Statistics Office','https://stats.gov.dm/census/','CENSUS'),
('GRD','Central Statistical Office','https://stats.gov.gd/about-us/','OFFICE'),
('GUY','Bureau of Statistics','https://statisticsguyana.gov.gy/census/','CENSUS'),
('HTI','Institut Haïtien de Statistique et d’Informatique','https://www.ihsi.gouv.ht/','OFFICE'),
('JAM','Statistical Institute of Jamaica','https://statinja.gov.jm/census/popcensus/Popcensus2022Index.aspx','CENSUS'),
('MSR','Statistics Department Montserrat','https://statistics.gov.ms/census-2023-4/','CENSUS'),
('KNA','Department of Statistics','https://www.stats.gov.kn/topics/demographic-social-statistics/births-and-deaths/st-kitts-and-nevis-reported-birth-and-death-rates-2017-2023/','VITAL'),
('LCA','Central Statistical Office','https://stats.gov.lc/publications/','OFFICE'),
('VCT','Statistical Office','https://stats.gov.vc/census/census-data/','CENSUS'),
('SUR','Algemeen Bureau voor de Statistiek','https://statistics-suriname.org/censuskantoor/','CENSUS'),
('TTO','Central Statistical Office','https://cso.gov.tt/subjects/population-and-vital-statistics/population/','CENSUS')]
for c,p,u,t in national: add(c+'-NSO',c,t,countries[c]+' — '+p,p,u,note='National statistics entry point; discover editions and confirm coverage.')
add('CARICOM-NSO','REG','OFFICE','National statistical offices directory','CARICOM','https://statistics.caricom.org/?page_id=1261',dims=list(range(1,13)))
add('CARICOM-CENSUS','REG','CENSUS','2020 census round preliminary and final reports','CARICOM','https://statistics.caricom.org/?page_id=5545',note='Regional snapshot A, selected countries; differing census-year / Montserrat values detected in other official view.')
add('CARICOM-CENSUS-B','REG','CENSUS','2020 census round reports — alternate snapshot','CARICOM','https://statistics.caricom.org/?p=2151',note='Regional snapshot B, comparison source; not an independent statistical provider.')
add('CARICOM-DATA','REG','OFFICE','Available datasets and publications','CARICOM','https://statistics.caricom.org/?page_id=1937',dims=list(range(1,13)))
# Specific official publications; titles/periods kept separate from access dates.
add('TTO-MICS22','TTO','MICS','Trinidad and Tobago MICS 2022 survey findings','CSO and UNICEF','https://www.unicef.org/easterncaribbean/media/4076/file/Findings%20of%20MICS%20%282024%29.pdf','report','2022',2023,note='Report citation year 2023; selected WASH indicators from printed p.37 (PDF p.53).')
add('TTO-MICS-PORTAL','TTO','MICS','MICS survey reports','CSO','https://cso.gov.tt/multiple-indicator-cluster-survey-mics/')
add('TTO-MICS-CAT','TTO','MICS','TTO 2022 MICS6 microdata catalogue','UNICEF','https://micsnada.unicef.org/index.php/catalog/311','restricted_catalog','2022',access='permission required; do not redistribute or upload microdata')
add('JAM-SLC-PORTAL','JAM','SLC','Jamaica Survey of Living Conditions','STATIN','https://statinja.gov.jm/jslc.aspx')
add('JAM-SLC19','JAM','SLC','Jamaica Survey of Living Conditions 2019 overview','PIOJ','https://www.pioj.gov.jm/product/jamaica-survey-of-living-conditions-jslc-2019-overview/','report','2019',note='Free overview; full report separate.')
add('JAM-SLC19-FULL','JAM','SLC','Jamaica Survey of Living Conditions 2019 full report','PIOJ','https://www.pioj.gov.jm/product/jamaica-survey-of-living-conditions-jslc-2019/','report','2019',access='purchase required; link only')
add('JAM-MPI-NOTICE','JAM','MPI','Launch of Jamaica multidimensional poverty index','CDB','https://www.caribank.org/newsroom/news-and-events/jamaica-launches-first-ever-multidimensional-poverty-index-support-caribbean-development-bank','notice',year=2026,note='Announcement, not the underlying statistical report.')
add('BRB-CENSUS21','BRB','CENSUS','2021 Population and Housing Census','BSS','https://stats.gov.bb/wp-content/uploads/2024/02/2021-Population-and-Housing-Census.pdf','report','2021',note='Resident estimate and enumerated counts distinguished in preface.')
add('BHS-CENSUS22','BHS','CENSUS','2022 Census of Population and Housing — First Release','BNSI','https://cdn.bahamas.gov.bs/tenant/tenantbnsi/documents/2022-Census-Report-1st-Release-12-February-2025-FINAL-20250526040559.pdf','report','2022',2025,note='PDF p.8 explicitly dates census to 2022.')
add('BLZ-MPI22','BLZ','MPI','Multidimensional Poverty Index Report, 2022 Census','SIB','https://sib.org.bz/wp-content/uploads/MultidimensionalPovertyIndexReport_2022.pdf','report','2022',note='PDF p.24, section 5.1 and Table 2.')
add('BLZ-MPI23','BLZ','MPI','September 2023 Multidimensional Poverty Study','SIB','https://sib.org.bz/wp-content/uploads/MPI_2023-09.pdf','report','2023',note='Different study; no assumed comparability to census MPI.')
add('BLZ-MIG22','BLZ','MIGRATION','Migration Report, Belize 2022 Census','SIB','https://sib.org.bz/wp-content/uploads/20251020_BelizeCensusMigrationReport.pdf','report','2022',note='PDF p.15 describes collection design and timing.')
add('LCA-SLC16','LCA','SLC','National Report of Living Conditions 2016','OECS / Kairi Consultants via Saint Lucia CSO','https://www.stats.gov.lc/wp-content/uploads/2019/01/Saint-Lucia-National-Report-of-Living-Conditions-2016-Final_December-2018.pdf','report','2016',2018,note='PDF p.19; historical money-metric national poverty; not comparable with Belize MPI.')
add('GUY-CENSUS22','GUY','CENSUS','2022 Population and Housing Census preliminary findings','Bureau of Statistics','https://statisticsguyana.gov.gy/census/','dataset_summary','2022',note='Preliminary findings; not mid-year estimate.')
add('GUY-CENSUS-ACCESS','GUY','CENSUS','Access to Population & Housing Census Data and Reports','Government of Guyana','https://portal.gov.gy/services/access-to-population--housing-census-data-and-reports')
add('MSR-CENSUS23','MSR','CENSUS','Montserrat at a Glance 2023','Montserrat Statistics Department via CARICOM','https://statistics.caricom.org/wp-content/uploads/2025/10/Montserrat-At-A-Glance-2023.pdf','report','2023',note='Regional totals conflict; direct-report reconciliation outstanding.')
add('KNA-CENSUS22','KNA','CENSUS','Population and Housing Census Summary Report 2021–2022','Department of Statistics via Nevis Island Administration','https://nia.gov.kn/wp-content/uploads/2025/03/Census-Report-2021-2022.pdf','report','2021–2022',note='PDF p.13 describes 2022 count. Regional table labels 2021.')
add('VCT-CENSUS23','VCT','CENSUS','2023 census results and key indicators','Statistical Office','https://stats.gov.vc/census/census-data/','dataset_summary','2023')
add('VCT-HH23','VCT','CENSUS','Household population by census division 2023','Statistical Office','https://stats.gov.vc/census/census-data/household-population-by-census-division-2023/','dataset_summary','2023',note='Household population distinct from total; not merged.')
add('HTI-POP24','HTI','CENSUS','2024 disaggregated population estimates','IHSI','https://www.ihsi.gouv.ht/public/actualites/estimations-desagregees-de-la-population-haitienne-en-2024','dataset_summary','2024',2025,note='Modelled estimates, not census counts; does not satisfy census requirement.')
add('TTO-PSIP27','TTO','PSIP','Public Sector Investment Programme 2027','Ministry of Finance','https://www.finance.gov.tt/public-sector-investment-programme-2027/','report','FY2027',2026)
add('TTO-PSIPTOB27','TTO','PSIP','Public Sector Investment Programme Tobago 2027','Ministry of Finance','https://www.finance.gov.tt/public-sector-investment-programme-tobago-2027/','report','FY2027',2026)
add('TTO-BUDGET27','TTO','BUDGET','National Budget Statement 2027','Ministry of Finance','https://www.finance.gov.tt/national-budget-statement-2027-a-people-centred-approach-investing-in-communities-transforming-the-economy-and-securing-a-sustainable-future/','report','FY2027',2026)
add('TTO-NDC2','TTO','NDC','Trinidad and Tobago Second NDC','UNFCCC','https://unfccc.int/node/655496','report',year=2026,note='Second NDC submitted Jan 2026; check implementation period in document.')
add('TTO-NAP','TTO','NAP','National Adaptation Plan listing','UNFCCC','https://unfccc.int/ACR/Trinidad%20and%20Tobago','portal',note='NAP listed; locate exact attachment and version.')
add('TTO-UNRESULT24','TTO','UNRESULT','UN Trinidad and Tobago Annual Results Report 2024','UN Caribbean','https://caribbean.un.org/en/296255-united-nations-trinidad-and-tobago-annual-results-report-2024','report','2024',2025)
add('TTO-UNRESULT25','TTO','UNRESULT','2025 Annual Results Report of the UN in Trinidad and Tobago','UN Caribbean','https://caribbean.un.org/en/312332-2025-annual-results-report-un-trinidad-and-tobago','report','2025',2026)
add('TTO-CDB17','TTO','CDB','Country Strategy Paper 2017–2021','CDB','https://www.caribank.org/publications-and-resources/resource-library/country-documents/country-strategy-paper-trinidad-and-tobago-2017-2021','report','2017–2021',note='Historical strategy; do not imply current.')
add('TTO-IMF','TTO','IMF','Country reports and Article IV consultations','IMF','https://www.imf.org/en/countries/tto')
add('TTO-UNDP','TTO','UNDP','Country programme overview','UNDP','https://www.undp.org/trinidad-and-tobago/trinidad-and-tobago','portal','2022–2026')
add('REG-UNDP','REG','UNDP','Country programme documents (legal framework)','UNDP','https://www.undp.org/latin-america/legal-framework')
add('REG-CDB-CPA','REG','CPA','Enhanced Country Poverty Assessment — five components','CDB','https://www.caribank.org/newsroom/news-and-events/cdb-oecs-and-world-bank-partner-fight-poverty','notice',note='Discovery and methodology context; not country assessment report.')
add('REG-MSDCF','REG','CIP','UN Multi-Country Sustainable Development Cooperation Framework','UN Caribbean','https://caribbean.un.org/sites/default/files/2022-12/UN%20MSDCF%202022-2026.pdf','report','2022–2026',2022,note='Regional cooperation framework, not a national implementation plan.')
add('REG-UNRESULT24','REG','UNRESULT','2024 Regional Results Report','UN Caribbean','https://caribbean.un.org/en/308887-2024-regional-results-report','report','2024',2026)
add('ATG-MSDCF27','ATG','CIP','Antigua and Barbuda signs the new UN Cooperation Framework','UN Caribbean','https://caribbean.un.org/en/325795-antigua-and-barbuda-signs-new-un-cooperation-framework','notice','2027–2031',2026,note='Signing announcement; full successor framework text not acquired.')
add('REG-CEPAL','REG','OFFICE','CEPALSTAT data and publications','ECLAC','https://statistics.cepal.org/portal/cepalstat/?lang=en',dims=list(range(1,13)))
add('REG-SDG','REG','OFFICE','Global SDG indicators database','UN Statistics Division','https://unstats.un.org/sdgs/indicators/en/',dims=list(range(1,13)))
add('REG-ILOSTAT','REG','LFS','ILOSTAT labour statistics','ILO','https://ilostat.ilo.org/data/')
add('REG-HDI','REG','OFFICE','Human Development Data Center','UNDP','https://hdr.undp.org/data-center',dims=[3,5,6,9])
add('REG-ITU','REG','ICT','ITU DataHub information and terms','ITU','https://datahub.itu.int/about/')
add('REG-IDB','REG','IDB','Country strategies','IDB','https://www.iadb.org/en/who-we-are/country-offices/country-strategies')
add('REG-WB-MICRO','REG','OFFICE','Microdata catalogue','World Bank','https://microdata.worldbank.org/catalog','restricted_catalog',access='dataset-specific terms; no microdata in public GitHub',dims=[1,3,4,5,6,7,8])
add('REG-IPUMS','REG','CENSUS','IPUMS International census microdata terms','IPUMS','https://international.ipums.org/international/terms.shtml','restricted_catalog',access='commercial use and redistribution prohibited; link only')
add('REG-IPUMS-MICS','REG','MICS','IPUMS MICS data registration','IPUMS / UNICEF','https://mics.ipums.org/mics/register.shtml','restricted_catalog',access='UNICEF authorization; research purpose only; no redistribution')
add('REG-IPUMS-DHS','REG','DHS','IPUMS DHS registration','IPUMS / DHS Program','https://www.idhsdata.org/idhs/register.shtml','restricted_catalog',access='authorization required; no microdata in public GitHub')
add('REG-DHS','REG','DHS','DHS Program available datasets','DHS Program','https://www.dhsprogram.com/data/available-datasets.cfm','restricted_catalog',access='authorization and study-specific terms; link only')
add('REG-WDI','REG','OFFICE','World Bank Indicators API documentation','World Bank','https://datahelpdesk.worldbank.org/knowledgebase/articles/898581-api-basic-call-structures',dims=[1,2,3,4,5,6,7,8,9,10,12])
add('ARCHIVE-WDI','REG','ICT','Existing frozen Bridgewell R7c WDI internet-use input','World Bank / ITU','https://github.com/thom1505/Enterprise-AI-Automation-Toolkit/blob/95c956e209e24869261d1e66f121ff81d2a449ca/02_Digital_Inclusion/R7c/r7b_snapshot/results/raw_wdi.json','archive','2000–2024',note='Archived source; provider lastupdated 2026-12-16; not a fresh API request.')
add('REG-CDB-COUNTRY','REG','CDB','Country documents and engagement strategies','CDB','https://www.caribank.org/publications-and-resources/resource-library/country-documents')
add('DMA-CDB26','DMA','CDB','Country Engagement Strategy: Dominica 2026–2030','CDB','https://www.caribank.org/publications-and-resources/resource-library/country-documents/country-engagement-strategy-dominica-2026-30','report','2026–2030',2026)
add('HTI-CDB26','HTI','CDB','Country Engagement Strategy: Haiti 2026–2028','CDB','https://www.caribank.org/publications-and-resources/resource-library/country-documents/country-engagement-strategy-haiti-2026-28','report','2026–2028',2026)
add('GUY-WB23','GUY','WB','Country Partnership Framework FY2023–2026','World Bank','https://documents.worldbank.org/en/publication/documents-reports/documentdetail/099042423133024404','report','FY2023–2026',2023)
add('JAM-WB24','JAM','WB','Country Partnership Framework FY2024–2027','World Bank','https://documents.worldbank.org/en/publication/documents-reports/documentdetail/099041024090016266','report','FY2024–2027',2024)
add('TTO-VISION','TTO','NDS','Vision 2030 national development strategy portal','Ministry of Planning, Economic Affairs & Development','https://www.planning.gov.tt/newsite/vision-2030/','portal','2016–2030')
add('REG-NDC','REG','NDC','Nationally determined contributions registry','UNFCCC','https://unfccc.int/NDCREG')
add('REG-NAP','REG','NAP','Submitted national adaptation plans','NAP Central','https://www.napcentral.org/submitted-NAPs')
add('REG-WDI-INTERNET','REG','ICT','Individuals using the Internet (% of population)','World Bank / ITU','https://data.worldbank.org/indicator/IT.NET.USER.ZS','portal',access='CC BY 4.0 stated on indicator page; credit ITU and World Bank',note='Current page may have revisions beyond frozen R7c archive.')
dump('sources.json',R)
# Small factual table snapshots transcribed from the two official CARICOM views.
cols=['iso3','year','population','sex_ratio','dependency_ratio','median_age','dwellings']
a=[['BHS',2022,398165,92.8,54,33,144128],['BRB',2021,269090,93.5,52,42.5,73571],['BLZ',2022,397484,97,49.8,25.7,110718],['GRD',2022,109021,100.1,53.7,34.7,40990],['GUY',2022,878674,100.7,None,None,218019],['JAM',2022,2774538,None,None,None,926815],['MSR',2023,4396,99.6,56.3,41.5,2252],['KNA',2021,51320,95,40.5,34,21677],['LCA',2022,171832,97.2,44.5,36.8,65951],['VCT',2023,108764,101,49.6,36.3,38969]]
b=[x.copy() for x in a if x[0]!='VCT']
for x in b:
 if x[0]=='BHS': x[1]=2021
 if x[0]=='MSR': x[2]=4386;x[5]=43.5
dump('census_snapshots.json',{'columns':cols,'a':{'source_id':'CARICOM-CENSUS','locator':'CARICOM Population & Housing Census Snapshot—Selected Countries','rows':a},'b':{'source_id':'CARICOM-CENSUS-B','locator':'CARICOM Population & Housing Census Snapshot—Selected Countries','rows':b},'additional_checks':[{'iso3':'BHS','field':'year','value':2022,'source_id':'BHS-CENSUS22','locator':'PDF p.8'},{'iso3':'KNA','field':'year','value':2022,'source_id':'KNA-CENSUS22','locator':'PDF p.13'}]})
# Each value tied to a specific population/denominator and source locator. No person-level records.
obs=[]
def value(c,i,label,y,v,unit,g,s,loc,dim,definition):
 obs.append(dict(iso3=c,indicator=i,label=label,year=y,value=v,unit=unit,group=g,source_id=s,locator=loc,dimension=dim,definition=definition))
for code,label,v,definition in [
 ('WS.1','Improved drinking water source',99.5,'Household members using an improved source'),
 ('WS.2','Basic drinking water service',99.4,'Household members using an improved source with collection round trip <=30 minutes'),
 ('WS.3','Drinking water available when needed',70.0,'Household members with a source available when needed'),
 ('WS.4','E. coli detected at source',12.9,'Household members with source water tested and contaminated'),
 ('WS.5','E. coli detected in household drinking water',16.3,'Household members with household drinking water tested and contaminated'),
 ('WS.6','Safely managed drinking water service',58.2,'Household members with improved source on premises available when needed and tested free of E. coli'),
 ('WS.7','Handwashing facility with water and soap',86.2,'Household members with handwashing facility with water and soap/detergent')]:
 value('TTO',code,label,2022,v,'percent','national','TTO-MICS22','printed p.37 / PDF p.53',8,definition)
for grp,inc,intens,mpi in [('rural',37.4,39.2,.147),('urban',11.8,33.8,.040)]:
 for indicator,label,v,u,defn in [('MPI_H','MPI incidence',inc,'percent','Share of population classified as multidimensionally poor'),('MPI_A','MPI intensity',intens,'percent','Mean deprivation among multidimensionally poor'),('MPI_INDEX','MPI index',mpi,'index','Incidence × intensity as fractions; published index')]:
  value('BLZ',indicator,label,2022,v,u,grp,'BLZ-MPI22','section 5.1, PDF p.24; Fig.5 / Table 2',3,defn)
for grp,y,v in [('national',2006,28.8),('national',2016,25.0),('rural',2006,41.0),('rural',2016,32.9)]:
 value('LCA','POV_NAT','National money-metric poverty headcount',y,v,'percent',grp,'LCA-SLC16','Executive summary PDF p.19',3,'Share of population below the national money-metric poverty line; historical estimate')
for y,v in [(2012,746955),(2022,878674)]: value('GUY','CENSUS_NATIONAL','Census population count',y,v,'persons','national','GUY-CENSUS22','Snapshot of Guyana — preliminary findings',1,'Census count; 2022 preliminary')
for grp,v in [('coastal regions',765852),('hinterland regions',112822)]:
 value('GUY','REGIONAL_CENSUS','Preliminary regional population count',2022,v,'persons',grp,'GUY-CENSUS22','Regional Population',1,'Census count, regional grouping; preliminary')
for y,v in [(2012,204625),(2022,271946)]:
 value('GUY','HOUSEHOLDS','Household count',y,v,'households','national','GUY-CENSUS22','Household count and size',1,'Preliminary for 2022')
for y,v in [(2012,3.65),(2022,3.23)]:
 value('GUY','HOUSEHOLD_SIZE','Average household size',y,v,'persons per household','national','GUY-CENSUS22','Household count and size',1,'Average number of persons per household')
for y,v in [(2012,1.10),(2022,3.07)]:
 value('GUY','FOREIGN_BORN','Foreign-born share of resident population',y,v,'percent','national','GUY-CENSUS22','Local and foreign-born population',7,'Excludes no-contact and institutional population; source warns migrant population may be understated')
dump('report_observations.json',obs)
