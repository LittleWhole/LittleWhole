import base64,json,os,urllib.request
from pathlib import Path
user=os.getenv('PROFILE','littlewhole')
if not os.getenv("PROFILE"): raise ValueError("Set PROFILE")
if user:
    query="""query($name:String!){user(login:$name){followers{totalCount} repositories(privacy:PUBLIC,ownerAffiliations:[OWNER]){totalCount} contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}"""
    req=urllib.request.Request('https://api.github.com/graphql',json.dumps(dict(query=query,variables=dict(name=user))).encode(),{'Authorization':'Bearer '+os.environ['TOKEN'],'Content-Type':'application/json'})
    data=json.load(urllib.request.urlopen(req))['data']['user']
    cal=data['contributionsCollection']['contributionCalendar']
    weeks=[sum(day['contributionCount'] for day in w['contributionDays']) for w in cal['weeks']]
    repos,followers,total=data['repositories']['totalCount'],data['followers']['totalCount'],cal['totalContributions']
    label="Past year"
for mode in ('dark','light'):
    dark=mode=='dark'
    ink,sub,paper,side,blue,tool,selected=('#f5f5f7','#b7b7bb','#222225','#302f31','#52aaff','#303033','#49494d') if dark else ('#222224','#737377','#fff','#f6f5f4','#007aff','#fafafa','#dedddc')
    bg=base64.b64encode(Path(mode+'.png').read_bytes()).decode()
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1000" height="360" viewBox="0 0 1000 360">
    <image width="1000" height="360" xlink:href="data:image/png;base64,{bg}"/>
    <g font-family="-apple-system, Helvetica Neue, Arial, sans-serif" fill="{ink}">
    <rect x="80" y="43" width="840" height="274" rx="19" fill="{side}" fill-opacity=".9" stroke="white" stroke-opacity=".33"/>
    <path fill="{paper}" d="M275 43H901Q920 43 920 62V298Q920 317 901 317H275Z"/>
    <rect x="91" y="126" width="173" height="34" rx="9" fill="{selected}" opacity=".85"/>
    '''
    def txt(x,y,s,size=15,col=ink,weight=400,anchor='start'):
        return f'<text x="{x}" y="{y}" font-weight="{weight}" font-size="{size}" text-anchor="{anchor}" fill="{col}">{s}</text>'
    for i,c in enumerate(['#ff5f57','#ffbd2e','#28c840']):
        svg+=f'<circle cx="{104+22*i}" cy="71" r="7" fill="{c}"/>'
    svg+=txt(101,116,'GitHub',13,sub,600)
    icons=['M4 16v-5m5 5V3m5 13V8','M1 5q0-2 2-2h4l2 2h6q2 0 2 2v8H1Zm0 3h16','M7 9a3.3 3.3 0 1 0 0-6.6A3.3 3.3 0 0 0 7 9ZM1 16q0-5 6-5t6 5ZM13 3q5 3 0 6m1 2q3 1 3 5']
    for i,(name,count) in enumerate([('Overview',''),('Repositories',repos),('Followers',followers)]):
        y=148+i*37
        svg+=f'<path transform="translate(103 {y-14})" d="{icons[i]}" stroke="{blue}" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round" fill="none"/>'
        svg+=txt(130,y,name)+txt(252,y,count,14,sub,400,'end')
    for x,w in [(289,68),(817,43),(870,36)]:
        svg+=f'<rect x="{x}" y="55" width="{w}" height="33" rx="17" fill="{tool}" stroke="{ink}" stroke-opacity=".07"/>'
    svg+=f'''<g stroke="{ink}" fill="none" stroke-width="1.7" stroke-linecap="round">
    <path d="M309 65l-6 6 6 6"/><path opacity=".28" d="M337 65l6 6-6 6"/>
    <circle cx="886" cy="70" r="6"/><path d="M891 75l5 5"/></g>'''
    for x in (831,839,847):svg+=f'<circle cx="{x}" cy="72" r="1.65"/>'
    svg+=txt(370,78,user,min(18,720/len(user)),ink,700)
    svg+=txt(309,148,f'{total:,} contributions',23,ink,600)+txt(885,147,label,14,sub,400,'end')
    for i,n in enumerate(weeks):
        h=4+85*n/max(1,max(weeks))
        svg+=f'<rect x="{310+i*568/(len(weeks)-1)}" y="{265-h}" width="7.3" height="{h}" rx="3.65" fill="{blue}" opacity="{.48+.52*h/89}"/>'
    svg+=txt(309,291,'Weekly activity',13,sub)+txt(885,291,'Past year' if label!='Past year' else '',13,sub,400,'end')
    Path(mode+'.svg').write_text(svg+'</g></svg>')
