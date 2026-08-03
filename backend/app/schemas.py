from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field

class ORMModel(BaseModel): model_config = ConfigDict(from_attributes=True)
class Token(BaseModel): access_token: str; token_type: str = "bearer"
class UserCreate(BaseModel):
    name: str = Field(min_length=2,max_length=120)
    email: EmailStr
    password: str = Field(min_length=8,max_length=72)
class UserOut(ORMModel):
    id:int; name:str; email:EmailStr; created_at:datetime

class LeadIn(BaseModel):
    name:str
    company:str=""
    email:str=""
    phone:str=""
    source:str="Site"
    status:str="Novo"
    temperature:str="Morno"
    value:float=0
    probability:int=20
    score:int=50
    job_title:str=""
    industry:str=""
    notes:str=""
    last_contact:datetime|None=None
    next_action:str=""
class LeadOut(LeadIn,ORMModel):
    id:int; created_at:datetime

class ActivityIn(BaseModel):
    lead_id:int
    kind:str="Tarefa"
    title:str
    description:str=""
    due_at:datetime|None=None
    done:bool=False
class ActivityOut(ActivityIn,ORMModel):
    id:int; created_at:datetime; lead:LeadOut

class AutomationIn(BaseModel):
    name:str
    trigger_type:str="score_gt"
    trigger_value:str="75"
    action_type:str="create_task"
    action_value:str="Entrar em contato com lead prioritário"
    active:bool=True
class AutomationOut(AutomationIn,ORMModel):
    id:int; runs:int; last_run:datetime|None=None; created_at:datetime

class MessageRequest(BaseModel):
    lead_id:int
    channel:str="email"
    tone:str="consultivo"
    objective:str="agendar uma reunião de diagnóstico"
class MessageOut(ORMModel):
    id:int; lead_id:int; channel:str; tone:str; subject:str; body:str; created_at:datetime
