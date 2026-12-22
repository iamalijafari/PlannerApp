"""Disposable, loopback-only review fixture. Restart to reset all synthetic data."""
import json
import re
import uuid
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[2]
KEYS = {int(n): key for key,n in re.findall(r"(\w+) = (\d+)", (ROOT/"planner.ui/src/types/message-key.ts").read_text())}
MESSAGES = {p.stem.split(".")[-1]: {m.attrib["key"]:m.text for m in ElementTree.parse(p).iter("Message")} for p in (ROOT/"Planner.Application/Dictionaries").glob("Messages.*.xml")}


def node(title, offset=0):
    due = (date.today()+timedelta(days=offset)).isoformat()+"T00:00:00Z"
    return dict(id=str(uuid.uuid4()),title=title,description="",dueDate=due,createdAt=due,isCompleted=False)


def goal(title, week_title, tasks):
    week=dict(node(week_title),dailyPlans=[node(name,offset) for name,offset in tasks])
    month=dict(node("Field studies"),weeklyPlans=[week])
    return dict(node(title),yearlyPlans=[dict(node("Research year"),monthlyPlans=[month])])


goals=[
    goal("Coastal field guide","Fieldwork week",[("File yesterday’s tide notes",-1),("Sketch the salt marsh",0),("Index the specimens",0),("Map the inlet",2)]),
    goal("Herbarium","Specimen week",[("Press the first specimen",0),("Label the collection",1)]),
    goal("راهنمای گیاهان ساحلی","هفتهٔ ساحل",[("ثبت یادداشت‌های دیروز",-1),("طراحی گیاهان ساحل",0),("فهرست کردن نمونه‌ها",0),("بررسی مسیر بعدی",2)]),
]


class Handler(BaseHTTPRequestHandler):
    def reply(self,value=None,status=200,plain=False):
        self.send_response(status)
        self.send_header("Access-Control-Allow-Origin","http://127.0.0.1:3000")
        self.send_header("Access-Control-Allow-Headers","Content-Type")
        self.send_header("Access-Control-Allow-Methods","GET,POST,PUT,PATCH,OPTIONS")
        self.send_header("Content-Type","text/plain;charset=utf-8" if plain else "application/json")
        self.end_headers()
        data=value if plain else json.dumps(dict(success=status==200,result=value,messageKey=0))
        self.wfile.write(data.encode())

    def do_OPTIONS(self):
        self.reply()

    def serve(self):
        parts=self.path.split("?")[0].removeprefix("/api/").split("/")
        kind=parts[0]
        body=json.loads(self.rfile.read(int(self.headers.get("Content-Length",0))) or "{}")
        if kind=="translation":
            key=KEYS[body["messageKey"]]
            return self.reply(MESSAGES["fa" if body["language"]==0 else "en"].get(key,key),plain=True)
        months=[m for g in goals for y in g["yearlyPlans"] for m in y["monthlyPlans"]]
        weeks=[w for m in months for w in m["weeklyPlans"]]
        if kind=="report":
            summaries=[]
            for g in goals:
                leaves=[d for y in g["yearlyPlans"] for m in y["monthlyPlans"] for w in m["weeklyPlans"] for d in (w["dailyPlans"] or [w])]
                done=sum(d["isCompleted"] for d in leaves)
                summaries.append(dict(id=g["id"],title=g["title"],description="",dueDate=g["dueDate"],isCompleted=False,
                                      completedLeafPlans=done,totalLeafPlans=len(leaves),progressPercentage=round(100*done/len(leaves)),status="in-progress" if done else "planned"))
            done=sum(g["completedLeafPlans"] for g in summaries)
            total=sum(g["totalLeafPlans"] for g in summaries)
            return self.reply(dict(goals=summaries,totalGoals=len(goals),activeGoals=len(goals),overdueGoals=0,completedGoals=0,
                                   completedLeafPlans=done,totalLeafPlans=total,overallProgressPercentage=round(100*done/total)))
        if kind=="goal":
            return self.reply(next(g for g in goals if g["id"]==parts[1]) if len(parts)>1 else goals)
        if self.command=="POST" and kind in ("weeklyplan","dailyplan"):
            weekly=kind=="weeklyplan"
            parent=next(p for p in (months if weekly else weeks) if p["id"]==body["monthlyPlanId" if weekly else "weeklyPlanId"])
            item=dict(node(body["title"]),dueDate=body["dueDate"],description=body["description"])
            if weekly:
                item["dailyPlans"]=[]
            parent["weeklyPlans" if weekly else "dailyPlans"].append(item)
            return self.reply(item)
        if self.command=="PATCH" and kind=="dailyplan" and parts[2]=="schedule":
            assert set(body)=={"title","dueDate"}
            item=next(d for w in weeks for d in w["dailyPlans"] if d["id"]==parts[1])
            item.update(body)
            return self.reply(True)
        if self.command=="PUT" and kind=="dailyplan":
            item=next(d for w in weeks for d in w["dailyPlans"] if d["id"]==parts[1])
            if len(parts)==3:
                item["isCompleted"]=True
            else:
                item.update({k:body[k] for k in ("title","description","dueDate","isCompleted")})
            return self.reply(True)
        self.reply(None,404)

    do_GET=do_POST=do_PUT=do_PATCH=serve


if __name__=="__main__":
    ThreadingHTTPServer(("127.0.0.1",5010),Handler).serve_forever()
