import json
from contextlib import asynccontextmanager
from collections import defaultdict
from datetime import datetime, timedelta
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from openai import OpenAI
from sqlalchemy.orm import Session, joinedload
from .auth import get_current_user, hash_password
from .auth_router import router as auth_router
from .config import OPENAI_API_KEY, OPENAI_MODEL
from .db import Base, SessionLocal, engine, get_db
from .models import Activity, Automation, AutomationLog, GeneratedMessage, Lead, User
from .schemas import ActivityIn, ActivityOut, AutomationIn, AutomationOut, LeadIn, LeadOut, MessageOut, MessageRequest

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine); seed_demo()
    yield

app=FastAPI(title="PulseAI Sales API",version="1.0.0",lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=["*"],allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
app.include_router(auth_router)

def seed_demo():
    db=SessionLocal()
    try:
        if db.query(User).filter(User.email=="demo@pulseai.com").first(): return
        user=User(name="Murilo Demo",email="demo@pulseai.com",password_hash=hash_password("Demo123!"));db.add(user);db.flush()
        leads=[
          Lead(user_id=user.id,name="Ana Carvalho",company="Orbit Tech",email="ana@orbit.tech",phone="(11) 99921-4002",source="LinkedIn",status="Qualificado",temperature="Quente",value=28000,probability=65,score=92,job_title="Head de Operações",industry="SaaS",notes="Busca reduzir tempo operacional em 30%.",last_contact=datetime.utcnow()-timedelta(days=1),next_action="Enviar proposta personalizada"),
          Lead(user_id=user.id,name="Rafael Mendes",company="Mendes Log",email="rafael@mendeslog.com",phone="(31) 98811-0101",source="Indicação",status="Proposta",temperature="Quente",value=42000,probability=80,score=88,job_title="Diretor Comercial",industry="Logística",notes="Decisor principal. Reunião positiva.",last_contact=datetime.utcnow()-timedelta(hours=8),next_action="Negociar condições"),
          Lead(user_id=user.id,name="Bianca Alves",company="Studio BA",email="bianca@studioba.com",phone="(21) 99770-1202",source="Instagram",status="Contato",temperature="Morno",value=12000,probability=35,score=67,job_title="CEO",industry="Design",notes="Interessada em automação do atendimento.",last_contact=datetime.utcnow()-timedelta(days=4),next_action="Realizar demonstração"),
          Lead(user_id=user.id,name="Carlos Nogueira",company="Nogueira Foods",email="carlos@nogueirafoods.com",phone="(19) 99120-1190",source="Site",status="Novo",temperature="Morno",value=18000,probability=20,score=58,job_title="Gerente de Marketing",industry="Alimentos",notes="Baixou o material sobre CRM.",next_action="Fazer primeiro contato"),
          Lead(user_id=user.id,name="Fernanda Lima",company="FinUp",email="fernanda@finup.io",phone="(11) 99810-1201",source="Evento",status="Negociação",temperature="Quente",value=65000,probability=90,score=96,job_title="COO",industry="Fintech",notes="Aguardando validação jurídica.",last_contact=datetime.utcnow()-timedelta(hours=3),next_action="Acompanhar contrato"),
          Lead(user_id=user.id,name="João Pedro",company="JP Commerce",email="joao@jpcommerce.com",phone="(41) 99614-3322",source="Google Ads",status="Perdido",temperature="Frio",value=9500,probability=0,score=31,job_title="Founder",industry="E-commerce",notes="Sem orçamento neste trimestre.",last_contact=datetime.utcnow()-timedelta(days=12),next_action="Nutrir em 60 dias"),
        ]
        db.add_all(leads);db.flush()
        db.add_all([
          Activity(user_id=user.id,lead_id=leads[0].id,kind="Tarefa",title="Enviar proposta personalizada",due_at=datetime.utcnow()+timedelta(hours=4)),
          Activity(user_id=user.id,lead_id=leads[1].id,kind="Reunião",title="Call de negociação",due_at=datetime.utcnow()+timedelta(days=1,hours=2)),
          Activity(user_id=user.id,lead_id=leads[2].id,kind="Ligação",title="Confirmar demonstração",due_at=datetime.utcnow()+timedelta(days=2)),
        ])
        autos=[
          Automation(user_id=user.id,name="Lead quente → tarefa imediata",trigger_type="score_gt",trigger_value="85",action_type="create_task",action_value="Entrar em contato em até 2 horas"),
          Automation(user_id=user.id,name="Proposta → acompanhamento",trigger_type="status_is",trigger_value="Proposta",action_type="create_task",action_value="Acompanhar proposta comercial"),
          Automation(user_id=user.id,name="Lead parado → reativação",trigger_type="inactivity_days",trigger_value="7",action_type="set_status",action_value="Reativação"),
        ]
        db.add_all(autos);db.commit()
    finally: db.close()

@app.get('/health')
def health(): return {'status':'ok','service':'pulseai-sales'}

def owned(model,item_id,user_id,db):
    item=db.query(model).filter(model.id==item_id,model.user_id==user_id).first()
    if not item: raise HTTPException(404,'Registro não encontrado.')
    return item

def lead_json(l):
    return {c.name:getattr(l,c.name) for c in l.__table__.columns}

@app.get('/dashboard')
def dashboard(user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    leads=db.query(Lead).filter(Lead.user_id==user.id).all()
    activities=db.query(Activity).options(joinedload(Activity.lead)).filter(Activity.user_id==user.id).order_by(Activity.done,Activity.due_at).all()
    won=[l for l in leads if l.status=='Ganho']; active=[l for l in leads if l.status not in ('Ganho','Perdido')]
    pipeline=sum(l.value*l.probability/100 for l in active)
    source=defaultdict(int);status=defaultdict(lambda:{'count':0,'value':0})
    for l in leads:
        source[l.source]+=1;status[l.status]['count']+=1;status[l.status]['value']+=l.value
    return {
      'total_leads':len(leads),'hot_leads':sum(l.score>=80 for l in leads),'pipeline':pipeline,
      'won_value':sum(l.value for l in won),'conversion':round(len(won)/len(leads)*100,1) if leads else 0,
      'by_source':[{'name':k,'value':v} for k,v in source.items()],
      'by_status':[{'status':k,**v} for k,v in status.items()],
      'top_leads':[lead_json(l) for l in sorted(leads,key=lambda x:x.score,reverse=True)[:5]],
      'next_activities':[{'id':a.id,'title':a.title,'kind':a.kind,'due_at':a.due_at,'done':a.done,'lead':{'id':a.lead.id,'name':a.lead.name,'company':a.lead.company}} for a in activities[:6]]
    }

@app.get('/leads',response_model=list[LeadOut])
def list_leads(status:str|None=None,user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    q=db.query(Lead).filter(Lead.user_id==user.id)
    if status:q=q.filter(Lead.status==status)
    return q.order_by(Lead.score.desc(),Lead.created_at.desc()).all()
@app.post('/leads',response_model=LeadOut,status_code=201)
def create_lead(payload:LeadIn,user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    item=Lead(user_id=user.id,**payload.model_dump()); item.score=calculate_score(item);db.add(item);db.commit();db.refresh(item);return item
@app.put('/leads/{item_id}',response_model=LeadOut)
def update_lead(item_id:int,payload:LeadIn,user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    item=owned(Lead,item_id,user.id,db)
    for k,v in payload.model_dump().items():setattr(item,k,v)
    item.score=calculate_score(item);db.commit();db.refresh(item);return item
@app.patch('/leads/{item_id}/status',response_model=LeadOut)
def update_status(item_id:int,status:str,user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    item=owned(Lead,item_id,user.id,db);item.status=status;item.probability=status_probability(status);db.commit();db.refresh(item);return item
@app.delete('/leads/{item_id}',status_code=204)
def delete_lead(item_id:int,user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    item=owned(Lead,item_id,user.id,db)
    db.query(Activity).filter(Activity.lead_id==item.id).delete(synchronize_session=False)
    db.query(GeneratedMessage).filter(GeneratedMessage.lead_id==item.id).delete(synchronize_session=False)
    db.query(AutomationLog).filter(AutomationLog.lead_id==item.id).delete(synchronize_session=False)
    db.delete(item);db.commit()

@app.post('/webhooks/leads',response_model=LeadOut,status_code=201)
def webhook_lead(payload:LeadIn,x_webhook_key:str|None=Header(default=None),db:Session=Depends(get_db)):
    user=db.query(User).filter(User.email=='demo@pulseai.com').first()
    if not user: raise HTTPException(503,'Conta receptora não configurada.')
    item=Lead(user_id=user.id,**payload.model_dump());item.score=calculate_score(item);db.add(item);db.commit();db.refresh(item);return item

def calculate_score(lead):
    score=35
    score+=15 if lead.email else 0;score+=8 if lead.phone else 0;score+=12 if lead.company else 0
    score+=12 if lead.job_title.lower() in ('ceo','coo','diretor comercial','head de operações','founder') else 4 if lead.job_title else 0
    score+=10 if lead.source in ('Indicação','Evento','LinkedIn') else 4
    score+=8 if lead.value>=30000 else 4 if lead.value>=10000 else 0
    score+=5 if lead.temperature=='Quente' else -8 if lead.temperature=='Frio' else 0
    return max(0,min(100,score))
def status_probability(status): return {'Novo':10,'Contato':25,'Qualificado':50,'Proposta':70,'Negociação':85,'Ganho':100,'Perdido':0,'Reativação':15}.get(status,20)

@app.post('/ai/score/{lead_id}',response_model=LeadOut)
def ai_score(lead_id:int,user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    lead=owned(Lead,lead_id,user.id,db);lead.score=calculate_score(lead)
    lead.temperature='Quente' if lead.score>=80 else 'Morno' if lead.score>=50 else 'Frio'
    db.commit();db.refresh(lead);return lead

@app.post('/ai/message',response_model=MessageOut)
def generate_message(payload:MessageRequest,user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    lead=owned(Lead,payload.lead_id,user.id,db)
    subject,body=build_message(lead,payload.channel,payload.tone,payload.objective)
    item=GeneratedMessage(user_id=user.id,lead_id=lead.id,channel=payload.channel,tone=payload.tone,subject=subject,body=body)
    db.add(item);db.commit();db.refresh(item);return item

def build_message(lead,channel,tone,objective):
    if OPENAI_API_KEY:
        try:
            client=OpenAI(api_key=OPENAI_API_KEY)
            prompt=f'''Crie uma mensagem comercial em português do Brasil.
Canal: {channel}. Tom: {tone}. Objetivo: {objective}.
Lead: {lead.name}, cargo {lead.job_title}, empresa {lead.company}, segmento {lead.industry}.
Contexto: {lead.notes}. Próxima ação: {lead.next_action}.
Retorne JSON estrito com subject e body. Não invente resultados nem promessas.'''
            response=client.responses.create(model=OPENAI_MODEL,input=prompt)
            data=json.loads(response.output_text)
            return data.get('subject','Uma ideia para a '+lead.company),data.get('body','')
        except Exception: pass
    first=lead.name.split()[0]
    subject=f"{lead.company or first}: uma próxima etapa prática"
    if channel=='whatsapp':
        body=f"Olá, {first}! Tudo bem? Analisei o contexto da {lead.company or 'sua empresa'} e acredito que existe uma oportunidade clara de avançar em {objective}. Posso te mostrar uma proposta objetiva, focada no cenário que conversamos?"
        return '',body
    body=f"Olá, {first},\n\nObrigado pelo contato e pelo contexto sobre a {lead.company or 'sua empresa'}. Considerando {lead.notes or 'os objetivos apresentados'}, preparei uma abordagem direta para {objective}.\n\nA ideia é avançarmos com uma conversa curta, validar prioridades e definir a solução mais adequada sem adicionar complexidade desnecessária.\n\nFaz sentido reservar 20 minutos nesta semana?\n\nAbraço,\nEquipe PulseAI"
    return subject,body

@app.get('/messages',response_model=list[MessageOut])
def list_messages(user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    return db.query(GeneratedMessage).filter(GeneratedMessage.user_id==user.id).order_by(GeneratedMessage.created_at.desc()).limit(20).all()

@app.get('/activities',response_model=list[ActivityOut])
def list_activities(user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    return db.query(Activity).options(joinedload(Activity.lead)).filter(Activity.user_id==user.id).order_by(Activity.done,Activity.due_at).all()
@app.post('/activities',response_model=ActivityOut,status_code=201)
def create_activity(payload:ActivityIn,user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    owned(Lead,payload.lead_id,user.id,db);item=Activity(user_id=user.id,**payload.model_dump());db.add(item);db.commit();db.refresh(item);return item
@app.patch('/activities/{item_id}/toggle',response_model=ActivityOut)
def toggle_activity(item_id:int,user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    item=owned(Activity,item_id,user.id,db);item.done=not item.done;db.commit();db.refresh(item);return item

@app.get('/automations',response_model=list[AutomationOut])
def list_automations(user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    return db.query(Automation).filter(Automation.user_id==user.id).order_by(Automation.id).all()
@app.post('/automations',response_model=AutomationOut,status_code=201)
def create_automation(payload:AutomationIn,user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    item=Automation(user_id=user.id,**payload.model_dump());db.add(item);db.commit();db.refresh(item);return item
@app.patch('/automations/{item_id}/toggle',response_model=AutomationOut)
def toggle_automation(item_id:int,user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    item=owned(Automation,item_id,user.id,db);item.active=not item.active;db.commit();db.refresh(item);return item
@app.delete('/automations/{item_id}',status_code=204)
def delete_automation(item_id:int,user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    item=owned(Automation,item_id,user.id,db)
    db.query(AutomationLog).filter(AutomationLog.automation_id==item.id).delete(synchronize_session=False)
    db.delete(item);db.commit()
@app.post('/automations/run')
def run_automations(user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    automations=db.query(Automation).filter(Automation.user_id==user.id,Automation.active==True).all();leads=db.query(Lead).filter(Lead.user_id==user.id).all();executed=0
    for auto in automations:
      for lead in leads:
        match=False
        if auto.trigger_type=='score_gt': match=lead.score>float(auto.trigger_value)
        elif auto.trigger_type=='status_is': match=lead.status==auto.trigger_value
        elif auto.trigger_type=='inactivity_days': match=bool(lead.last_contact and lead.last_contact<datetime.utcnow()-timedelta(days=int(auto.trigger_value)))
        if not match: continue
        duplicate=db.query(AutomationLog).filter(AutomationLog.automation_id==auto.id,AutomationLog.lead_id==lead.id,AutomationLog.created_at>datetime.utcnow()-timedelta(hours=20)).first()
        if duplicate: continue
        if auto.action_type=='create_task':
          db.add(Activity(user_id=user.id,lead_id=lead.id,kind='Tarefa',title=auto.action_value,due_at=datetime.utcnow()+timedelta(hours=2)))
          message=f'Tarefa criada para {lead.name}'
        elif auto.action_type=='set_status':
          lead.status=auto.action_value;lead.probability=status_probability(lead.status);message=f'{lead.name} movido para {auto.action_value}'
        else: message=f'Automação aplicada em {lead.name}'
        db.add(AutomationLog(user_id=user.id,automation_id=auto.id,lead_id=lead.id,message=message));auto.runs+=1;executed+=1
      auto.last_run=datetime.utcnow()
    db.commit();return {'executed':executed}

@app.get('/automation-logs')
def automation_logs(user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    logs=db.query(AutomationLog).filter(AutomationLog.user_id==user.id).order_by(AutomationLog.created_at.desc()).limit(30).all()
    return [{'id':x.id,'message':x.message,'success':x.success,'created_at':x.created_at} for x in logs]
