# DaomuBilu 2.3.2 — AI-readable source snapshot

Exact source from the primary project. Full buildable files and original assets are in the verified multipart archive.

## `project/actor_motion.gd`

```gdscript
extends RefCounted
class_name LanternActorMotion
const WALK:Texture2D=preload("res://assets/motion/walk.png")
const COMBAT:Texture2D=preload("res://assets/motion/combat.png")
const EXTRA_COMBAT:Texture2D=preload("res://assets/south/luo_combat.png")
const CELL:=240
const PEOPLE:Dictionary={"shen":0,"qiao":1,"wen":2,"sang":3}
var direction:Vector2i=Vector2i.UP
var stride:float=0.0
var stride_length:float=.17
var step_serial:int=0
var pulses:Dictionary={}
func step(dir:Vector2i,length:float=.17)->void:
	if dir==Vector2i.ZERO:return
	direction=dir;stride_length=length;stride=length;step_serial+=1
func tick(delta:float)->void:
	stride=maxf(0.,stride-delta)
	for id in pulses.keys().duplicate():
		var p:Dictionary=pulses[id]
		p.time=maxf(0.,float(p.time)-delta)
		if p.time<=0.:pulses.erase(id)
func direction_row(dir:Vector2i)->int:
	if dir==Vector2i.RIGHT:return 1
	if dir==Vector2i.DOWN:return 2
	if dir==Vector2i.LEFT:return 3
	return 0
func walk_col()->int:
	if stride<=0.:return 0
	var phase:=clampf(1.-stride/stride_length,0.,.999)
	var seq:Array=[1,2,3] if step_serial%2==0 else [3,2,1]
	return seq[mini(2,int(phase*3.))]
func rect_for(row:int,col:int)->Rect2:
	return Rect2(col*CELL,row*CELL,CELL,CELL)
func walk_rect()->Rect2:return rect_for(direction_row(direction),walk_col())
func trigger(id:String,state:String,duration:float=.45)->void:
	if not PEOPLE.has(id) and id!="luo_xun":return
	pulses[id]={"state":state,"time":duration,"length":duration}
func pose(id:String,hp:int)->Dictionary:
	var row:int=int(PEOPLE.get(id,0))
	var state:Dictionary=pulses.get(id,{})
	var t:float=float(state.get("time",0.))
	var total:float=maxf(.001,float(state.get("length",1.)))
	var progress:=1.-t/total
	var col:int=0
	var offset:=Vector2.ZERO
	var scale_f:=1.
	var mode:String=str(state.get("state","idle"))
	if hp<=0 and mode!="down":
		col=3;mode="down"
	elif mode=="attack":
		col=1 if progress>.12 and progress<.88 else 0
		offset=Vector2(4,-24)*sin(progress*PI);scale_f=1.+.07*sin(progress*PI)
	elif mode=="hurt":
		col=2 if progress<.78 else 0
		offset=Vector2(-5,10)*sin(progress*PI)
	elif mode=="down":
		col=2 if progress<.33 else 3
		offset=Vector2(0,5+12*progress)
	elif mode=="guard":
		col=0;offset=Vector2(0,4)*sin(progress*PI)
	if id=="luo_xun":return {"frame":rect_for(col/2,col%2),"texture":EXTRA_COMBAT,"state":mode,"offset":offset,"scale":scale_f,"col":col}
	return {"frame":rect_for(row,col),"texture":COMBAT,"state":mode,"offset":offset,"scale":scale_f,"col":col}

```

## `project/combat.gd`

```gdscript
extends RefCounted
class_name TombEncounter
static var SPECS:Dictionary={
	"m":{"name":"残役偶","hp":48,"attack":13,"guard":3,"reward":9,"kind":"mob","art":"res://assets/enemies/pole_keeper.jpg"},
	"pole":{"name":"撑篙翁","hp":138,"attack":21,"guard":7,"reward":24,"kind":"mini","art":"res://assets/enemies/pole_keeper.jpg"},
	"lamp":{"name":"十二灯母","hp":208,"attack":26,"guard":11,"reward":38,"kind":"guardian","art":"res://assets/enemies/lamp_mother.jpg"},
	"lamp_shard":{"name":"压链灯座","hp":48,"attack":12,"guard":4,"reward":0,"kind":"mob","art":"res://assets/enemies/lamp_mother.jpg"},
	"city_mob":{"name":"废尺役偶","hp":56,"attack":15,"guard":5,"reward":12,"kind":"mob","art":"res://assets/enemies/caliper.jpg"},
	"city_mini":{"name":"双钳巡尺","hp":156,"attack":23,"guard":8,"reward":30,"kind":"mini","art":"res://assets/enemies/caliper.jpg"},
	"city_guard":{"name":"负城将","hp":238,"attack":29,"guard":12,"reward":46,"kind":"guardian","art":"res://assets/enemies/city_general.jpg"},
	"snake_mob":{"name":"药柜游蛇","hp":46,"attack":17,"guard":2,"reward":10,"kind":"mob","art":"res://assets/enemies/wall_serpent.jpg"},
	"snake_mini":{"name":"挂壁婆","hp":151,"attack":24,"guard":5,"reward":30,"kind":"mini","art":"res://assets/enemies/wall_serpent.jpg"},
	"snake_guard":{"name":"千鳞母","hp":230,"attack":28,"guard":8,"reward":46,"kind":"guardian","art":"res://assets/enemies/mother_serpent.jpg"},
	"mirror_mob":{"name":"残影役偶","hp":58,"attack":18,"guard":5,"reward":15,"kind":"mob","art":"res://assets/enemies/mirror_officer.jpg"},
	"mirror_mini":{"name":"描眉客","hp":164,"attack":24,"guard":8,"reward":30,"kind":"mini","art":"res://assets/enemies/mask_guest.jpg"},
	"mirror_guard":{"name":"合面官","hp":249,"attack":30,"guard":13,"reward":48,"kind":"guardian","art":"res://assets/enemies/mirror_officer.jpg"},
	"mirror_echo":{"name":"镜中假影","hp":42,"attack":8,"guard":6,"reward":0,"kind":"mob","art":"res://assets/enemies/mobs/mirror_mob.jpg"},
	"bridge_mob":{"name":"落靴役偶","hp":64,"attack":20,"guard":7,"reward":15,"kind":"mob","art":"res://assets/enemies/boots_spirit.jpg"},
	"bridge_mini":{"name":"挂索校尉","hp":178,"attack":25,"guard":9,"reward":32,"kind":"mini","art":"res://assets/enemies/rope_sergeant.jpg"},
	"bridge_guard":{"name":"百履神","hp":268,"attack":32,"guard":14,"reward":52,"kind":"guardian","art":"res://assets/enemies/boots_spirit.jpg"},
	"imperial_mob":{"name":"当值铜偶","hp":70,"attack":22,"guard":9,"reward":18,"kind":"mob","art":"res://assets/enemies/seal_clerk.jpg"},
	"imperial_mini":{"name":"补名吏","hp":192,"attack":27,"guard":11,"reward":36,"kind":"mini","art":"res://assets/enemies/seal_clerk.jpg"},
	"imperial_guard":{"name":"千秋君","hp":295,"attack":34,"guard":15,"reward":64,"kind":"guardian","art":"res://assets/enemies/emperor.jpg"},
	"imperial_order":{"name":"护簿当值偶","hp":45,"attack":13,"guard":5,"reward":0,"kind":"mob","art":"res://assets/enemies/mobs/imperial_mob.jpg"}
}
static var EXTRA_SKILLS:Dictionary={}
var party
var enemies:Array[Dictionary]=[]
var active:bool=false
var outcome:String=""
var round_no:int=1
var cursor:int=0
var order:Array[String]=[]
var energy:Dictionary={}
var guarded:Dictionary={}
var exposed:Dictionary={}
var log:String=""
var target:int=0
var reward:int=0
var last_damage:int=0
var last_actor:String=""
var last_action:String=""
var action_serial:int=0
var encounter_id:String=""
var last_enemy_events:Array[Dictionary]=[]
var venom:Dictionary={}
var phase_value:int=1
var summoned:bool=false
func begin(p,kind:String)->bool:
	if not SPECS.has(kind):return false
	party=p;encounter_id=kind;active=true;outcome="";round_no=1;cursor=0;reward=0
	enemies.clear();energy.clear();guarded.clear();exposed.clear();venom.clear();last_enemy_events.clear();phase_value=1;summoned=false
	var initial:Array[String]=[kind]
	if kind=="lamp":initial.append("lamp_shard")
	if kind=="mirror_guard":initial.append("mirror_echo")
	for k in initial:
		var spec:Dictionary=SPECS[k]
		enemies.append({"id":k,"hp":spec.hp,"max":spec.hp,"guard":spec.guard,"attack":spec.attack,"armor_shift":0})
	for id in party.roster:energy[id]=0
	reset_order()
	if order.is_empty():active=false;outcome="defeat";return false
	log="发现："+enemy_name(0)+"。留意其下一步动作。"
	target=0;return true
func reset_order()->void:
	order.clear();cursor=0
	for id in party.roster:
		if party.members[id].hp>0:order.append(id)
func actor()->String:
	if cursor>=order.size():return ""
	return order[cursor]
func enemy_name(i:int)->String:
	return SPECS[enemies[i].id].name
func live_enemies()->Array[int]:
	var result:Array[int]=[]
	for i in range(enemies.size()):
		if enemies[i].hp>0:result.append(i)
	return result
func select_enemy(i:int)->bool:
	if not active or i<0 or i>=enemies.size() or enemies[i].hp<=0:return false
	target=i;return true
func special_name(id:String)->String:
	return {"shen":"破纹","qiao":"护舟","wen":"照隙","sang":"止伤"}.get(id,party.PEOPLE.get(id,{}).get("skill","专长"))
func e_id(i:int)->String:return enemies[i].id
# Different existing ordinary foes use the same armor/guard mechanics as
# bosses, but with lighter timings. This creates a reason to read their
# telegraph rather than spam the same command in every tomb.
func ordinary_phase(i:int)->String:
	var id:String=e_id(i)
	if SPECS[id].kind!="mob":return ""
	if id in ["city_mob","mirror_mob"] and round_no%3==2:return "brace"
	if id=="imperial_mob" and round_no%3==2:return "windup"
	if id=="imperial_mob" and round_no%3==0:return "heavy"
	return ""

func is_preparing(i:int)->bool:
	if i<0 or i>=enemies.size() or enemies[i].hp<=0:return false
	return (SPECS[e_id(i)].kind!="mob" and round_no%3==2) or ordinary_phase(i) in ["brace","windup"]

# The visible forecast and enemy settlement share precisely the same target
# calculation. If an earlier hit incapacitates someone, resolve against the
# surviving party; no hidden guaranteed target or auto battle.
func planned_targets(i:int)->Array[String]:
	var result:Array[String]=[]
	if i<0 or i>=enemies.size() or enemies[i].hp<=0 or is_preparing(i):return result
	var alive:Array[String]=[]
	for id in party.roster:
		if party.members[id].hp>0:alive.append(id)
	if alive.is_empty():return result
	if SPECS[e_id(i)].kind!="mob" and round_no%3==0:result.assign(alive)
	else:result.append(alive[posmod(round_no+i-1,alive.size())])
	return result

func target_hint(i:int)->String:
	if enemies[i].hp<=0:return "已停机"
	if is_preparing(i):return "本轮蓄势 · 不攻击"
	var chosen:=planned_targets(i)
	if chosen.size()>1:return "预判 · 全队"
	if chosen.size()==1:return "预判 · "+str(party.PEOPLE[chosen[0]].name)
	return "暂无可攻击目标"

func intent(i:int)->String:
	var k:String=SPECS[enemies[i].id].kind
	if k=="mob":
		match e_id(i):
			"city_mob":return "抱尺锁甲 · 可破纹" if ordinary_phase(i)=="brace" else "废尺砸击"
			"snake_mob":return "毒牙 · 防护可避毒"
			"mirror_mob":return "掩入镜影 · 护甲上升" if ordinary_phase(i)=="brace" else "残影探击"
			"bridge_mob":return "风靴重踏 · 耗体力" if round_no%3==0 else "风靴踢击"
			"imperial_mob":return "执戟蓄势" if ordinary_phase(i)=="windup" else ("铜戟重击" if ordinary_phase(i)=="heavy" else "铜戟刺击")
	if e_id(i).begins_with("abyss"):
		if k=="guardian":return "深渊三环合击全队" if round_no%3==0 else ("高压环合拢蓄势" if round_no%3==2 else "王戟重击")
		if k=="mini":return "配重坠击" if round_no%3==0 else ("石衡抬升" if round_no%3==2 else "石衡冲撞")
		return "铜螯高压夹击 · 耗体力" if round_no%3==0 else "铜螯夹击"
	if e_id(i).begins_with("door"):
		if k=="guardian":return "九门锁链合击" if round_no%3==0 else ("门轴回声蓄力" if round_no%3==2 else "门杖击打")
		if k=="mini":return "索门横压" if round_no%3==0 else ("重锁蓄势" if round_no%3==2 else "木门撞击")
		return "锁舌撞击"
	if e_id(i).begins_with("coral"):
		if k=="guardian":return "珊瑚巨臂合拢全队" if round_no%3==0 else ("珊瑚枝节舒展蓄力" if round_no%3==2 else "棘枝缠绕")
		if k=="mini":return "珊瑚棘扫" if round_no%3==0 else ("棘甲收缩" if round_no%3==2 else "礁拳冲击")
		return "礁鳗蛰伤 · 防护可避毒" if round_no%3==0 else "礁鳗咬击"
	if e_id(i).begins_with("sea"):
		if k=="guardian":return "满潮冲击全队" if round_no%3==0 else ("抬手涨潮蓄力" if round_no%3==2 else "潮环轰击")
		if k=="mini":return "潮轮急转" if round_no%3==0 else ("潮刻蓄力" if round_no%3==2 else "潮轮击打")
		return "潮浪冲击 · 耗体力" if round_no%3==0 else "海棘刺击"
	if e_id(i).begins_with("ship"):
		if k=="guardian":return "船钩横扫全队" if round_no%3==0 else ("扯紧横缆蓄力" if round_no%3==2 else "船钩刺击")
		if k=="mini":return "横缆绊扫" if round_no%3==0 else ("拉索蓄力" if round_no%3==2 else "湿索抽击")
		return "锈索绊击 · 耗体力" if round_no%3==0 else "锈螯夹击"
	if e_id(i).begins_with("city_sea"):
		if k=="guardian":return "石剑横压全队" if round_no%3==0 else ("海石重甲蓄力" if round_no%3==2 else "石剑劈击")
		if k=="mini":return "石枪环扫" if round_no%3==0 else ("石甲闭合" if round_no%3==2 else "石枪刺击")
		return "机关兽撞击"
	if e_id(i).begins_with("city"):
		if k=="guardian":return "换街震击全队" if round_no%3==0 else ("钟楼沉降蓄势" if round_no%3==2 else "石腿撞击")
		if k=="mini":return "双钳收口" if round_no%3==0 else ("固定一侧尺轨" if round_no%3==2 else "夹取")
	if e_id(i).begins_with("snake"):
		if k=="guardian":return "群蛇扑咬全队" if round_no%3==0 else ("温槽内蛇群扬头" if round_no%3==2 else "尾击")
		if k=="mini":return "贴墙扫尾" if round_no%3==0 else ("沿壁攀升蓄势" if round_no%3==2 else "前扑")
	if e_id(i).begins_with("mirror"):
		if k=="guardian":return "镜后剪臂齐动" if round_no%3==0 else ("冷镜聚光" if round_no%3==2 else "真轴伸臂")
		if k=="mini":return "借残影连击" if round_no%3==0 else ("掩入镜影" if round_no%3==2 else "近身格挡")
	if e_id(i).begins_with("bridge"):
		if k=="guardian":return "配重靴扫击全队" if round_no%3==0 else ("风靴转向蓄力" if round_no%3==2 else "重靴踏击")
		if k=="mini":return "横索回摆" if round_no%3==0 else ("外索绷紧" if round_no%3==2 else "剪臂下击")
	if e_id(i).begins_with("imperial"):
		if k=="guardian":return "十二落锤分批震击" if round_no%3==0 else ("冠偶发号蓄势" if round_no%3==2 else "值役偶撞击")
		if k=="mini":return "铜偶护簿齐击" if round_no%3==0 else ("抬印召役" if round_no%3==2 else "印床撞击")
	if k=="guardian":
		return "链索扫击全队" if round_no%3==0 else ("灯阵锁定，准备重击" if round_no%3==2 else "单体挥链")
	if k=="mini":
		return "收篙横扫" if round_no%3==0 else ("撑篙蓄势" if round_no%3==2 else "顶篙")
	return "近身撞击"
func can_act(action:String)->bool:
	if not active or actor().is_empty():return false
	if action=="skill":return energy.get(actor(),0)>=2 and party.members[actor()].stamina>=5
	return action in ["attack","guard","charge","flee"]
func strike(i:int,raw:int,ignore:int=0)->int:
	if i<0 or i>=enemies.size() or enemies[i].hp<=0:return 0
	var enemy:Dictionary=enemies[i]
	var plating:int=int(enemy.get("armor_shift",0))
	if ignore>=8 and plating>0:enemy.armor_shift=0
	var protection:int=maxi(0,int(enemy.guard)+plating-ignore-int(exposed.get(i,0)))
	var actual:int=maxi(1,raw-protection)
	actual=mini(actual,enemy.hp);enemy.hp-=actual
	return actual
func receive(id:String,raw:int)->int:
	var m:Dictionary=party.members[id]
	var protect:int=party.stat(id,"guard")+(12 if guarded.get(id,false) else 0)
	var dmg:=maxi(1,raw-protect)
	if guarded.get(id,false):dmg=ceili(dmg*0.55)
	m.hp=maxi(0,m.hp-dmg)
	if m.hp==0:m.wound=mini(3,m.wound+1)
	return dmg
func act(action:String)->bool:
	if not can_act(action):return false
	var id:=actor()
	var name:String=party.PEOPLE[id].name
	last_actor=id;last_action=action;last_damage=0;action_serial+=1;last_enemy_events.clear()
	if action=="flee":
		active=false;outcome="fled";log="队伍主动脱离战斗，无战利品。"
		party.members[id].stamina=maxi(0,party.members[id].stamina-8)
		return true
	if enemies[target].hp<=0:target=live_enemies()[0]
	match action:
		"attack":
			var raw:int=party.stat(id,"attack")
			if party.members[id].stamina<8:raw=maxi(3,raw-6)
			last_damage=strike(target,raw)
			energy[id]=mini(3,int(energy[id])+1)
			party.members[id].stamina=maxi(0,party.members[id].stamina-2)
			log="%s攻击%s，造成%d伤害。"%[name,enemy_name(target),last_damage]
		"guard":
			guarded[id]=true;energy[id]=mini(3,int(energy[id])+1)
			party.members[id].stamina=mini(party.PEOPLE[id].max_stamina,party.members[id].stamina+2)
			log=name+"稳住身位，减轻本轮反击。"
		"charge":
			energy[id]=mini(3,int(energy[id])+2)
			log=name+"调整呼吸，积攒两点气力。"
		"skill":
			energy[id]-=2
			party.members[id].stamina=maxi(0,party.members[id].stamina-5)
			match id:
				"shen":
					last_damage=strike(target,party.stat(id,"attack")+13,8)
					log="沈砚辨出裂纹，破纹%d伤害。"%last_damage
				"qiao":
					for ally in order:guarded[ally]=true
					last_damage=strike(target,party.stat(id,"attack")+4)
					log="乔苇护舟，全队获得防护。"
				"wen":
					exposed[target]=7
					last_damage=strike(target,party.stat(id,"attack")+5)
					log="温绫照亮接缝，目标防护下降。"
				"sang":
					var ally:String=id
					for a in order:
						if float(party.members[a].hp)/party.PEOPLE[a].max_hp<float(party.members[ally].hp)/party.PEOPLE[ally].max_hp:ally=a
					party.members[ally].hp=mini(party.PEOPLE[ally].max_hp,party.members[ally].hp+26)
					party.members[ally].wound=maxi(0,party.members[ally].wound-1)
					venom.erase(ally)
					log="桑照给"+party.PEOPLE[ally].name+"处理伤口。"
				_:
					if EXTRA_SKILLS.has(id) and EXTRA_SKILLS[id] is Callable:
						var result=EXTRA_SKILLS[id].call(self,id,target)
						if result is Dictionary:
							last_damage=int(result.get("damage",0));log=str(result.get("log","专长发动。"))
					else:
						last_damage=strike(target,party.stat(id,"attack")+5);log=name+"使用专长。"

	if encounter_id=="imperial_guard" and enemies[0].hp>0:
		var frac:=float(enemies[0].hp)/float(enemies[0].max)
		phase_value=3 if frac<=.35 else (2 if frac<=.72 else 1)
		if phase_value>=2 and not summoned:
			summoned=true
			var spec:Dictionary=SPECS.imperial_order
			enemies.append({"id":"imperial_order","hp":spec.hp,"max":spec.hp,"attack":spec.attack,"guard":spec.guard,"armor_shift":0})
			log+=" 铜偶受令站起！"
	if live_enemies().is_empty():
		active=false;outcome="victory"
		for e in enemies:reward+=int(SPECS[e.id].reward)
		log+=" 守卫停下了。"
		return true
	cursor+=1
	if cursor>=order.size():enemy_turn()
	return true
func enemy_turn()->void:
	var reports:Array[String]=[]
	last_enemy_events.clear()
	# Poison from the previous round remains independently timed; guarding limits new exposure.
	for id in venom.keys().duplicate():
		if int(venom[id])>0 and party.members[id].hp>0:
			var loss:int=mini(4,party.members[id].hp)
			party.members[id].hp-=loss;reports.append(party.PEOPLE[id].name+" 蛇毒-%d"%loss)
			venom[id]-=1
		if int(venom[id])<=0:venom.erase(id)
	for i in live_enemies():
		var alive:Array[String]=[]
		for id in party.roster:
			if party.members[id].hp>0:alive.append(id)
		if alive.is_empty():break
		var e:Dictionary=enemies[i]
		var kind:String=SPECS[e.id].kind
		var id_e:String=e.id
		var phase:=ordinary_phase(i)
		if is_preparing(i):
			if id_e.begins_with("city"):e.armor_shift=8 if id_e.begins_with("city_sea") else 5;reports.append(enemy_name(i)+" 锁甲+%d，可破纹"%e.armor_shift)
			elif id_e=="mirror_mob":e.armor_shift=4;reports.append(enemy_name(i)+" 镜影护甲+4，可破纹")
			else:reports.append(enemy_name(i)+"正在蓄势")
			last_enemy_events.append({"index":i,"id":id_e,"phase":"telegraph","targets":[],"damage":0})
			continue
		var targets:=planned_targets(i)
		var raw:int=int(e.attack)
		if kind!="mob" and round_no%3==0:raw+=5
		if phase=="heavy":raw+=6
		if id_e=="imperial_guard":raw+=3*maxi(0,phase_value-1)
		var total:=0
		for id in targets:
			var shield:bool=bool(guarded.get(id,false))
			var dmg:=receive(id,raw);total+=dmg
			if id_e.begins_with("snake") and not shield and party.members[id].hp>0:
				venom[id]=2;reports.append(party.PEOPLE[id].name+" 中毒2轮")
			if id_e.begins_with("abyss") and round_no%3==0 and not shield:
				party.members[id].stamina=maxi(0,party.members[id].stamina-14);reports.append(party.PEOPLE[id].name+" 受高压冲击，体力-14")
			if id_e.begins_with("coral") and round_no%3==0 and not shield:
				venom[id]=2;reports.append(party.PEOPLE[id].name+" 珊瑚蛰伤2轮")
			if id_e.begins_with("sea") and round_no%3==0 and not shield:
				party.members[id].stamina=maxi(0,party.members[id].stamina-10);reports.append(party.PEOPLE[id].name+" 潮浪窒息，体力-10")
			if id_e.begins_with("ship") and round_no%3==0 and not shield:
				party.members[id].stamina=maxi(0,party.members[id].stamina-7);reports.append(party.PEOPLE[id].name+" 被湿索绊住，体力-7")
			if id_e.begins_with("bridge") and round_no%3==0 and not shield:
				party.members[id].stamina=maxi(0,party.members[id].stamina-9);reports.append(party.PEOPLE[id].name+" 体力-9")
			reports.append(party.PEOPLE[id].name+" -%d"%dmg)
		last_enemy_events.append({"index":i,"id":id_e,"phase":"impact","targets":targets,"damage":total})
	if not reports.is_empty():log+=" | "+ "；".join(reports)
	round_no+=1;guarded.clear()
	reset_order()
	if order.is_empty():
		active=false;outcome="defeat";log="队伍已无法继续。紧急撤回营地。"

```

## `project/content_registry.gd`

```gdscript
extends RefCounted
class_name LanternContentRegistry
## Stable runtime registry. Existing canonical local IDs remain in saves; namespaced IDs are for external builders.
## Local modules are offline, registered before scene construction by trusted project code.
const Party=preload("res://party.gd")
const Regions=preload("res://regions.gd")
const Combat=preload("res://combat.gd")
const Shop=preload("res://shop.gd")
static var EXTRA_STORY:Dictionary={}
static var EXTRA_PLAY:Dictionary={}
static var MIGRATION_ALIASES:Dictionary={"character":{},"item":{},"equipment":{},"monster":{},"map":{},"story":{}}
static func valid_id(id:String)->bool:
	if id.length()<1 or id.length()>64:return false
	for ch in id:
		if not ch in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-":return false
	return true
static func fields(record:Dictionary,need:Array)->bool:
	for key in need:
		if not record.has(key):return false
	return true
static func register_character(id:String,record:Dictionary,skill:Callable=Callable())->bool:
	if not valid_id(id) or Party.PEOPLE.has(id) or not fields(record,["name","profession","max_hp","max_stamina","attack","guard","carry","skill","art"]):return false
	if int(record.max_hp)<=0 or int(record.max_stamina)<=0 or int(record.carry)<=0 or int(record.attack)<0 or int(record.guard)<0:return false
	if not ResourceLoader.exists(str(record.art)):return false
	Party.PEOPLE[id]=record.duplicate(true)
	if skill.is_valid():Combat.EXTRA_SKILLS[id]=skill
	return true
static func register_goods(id:String,record:Dictionary)->bool:
	if not valid_id(id) or Party.GOODS.has(id) or Party.EQUIPMENT.has(id) or Shop.CATALOG.has(id) or not fields(record,["name","weight","price","art"]):return false
	if int(record.weight)<=0 or int(record.price)<0 or not ResourceLoader.exists(str(record.art)):return false
	Party.GOODS[id]=record.duplicate(true);return true
static func register_equipment(id:String,record:Dictionary)->bool:
	if not valid_id(id) or Party.EQUIPMENT.has(id) or Party.GOODS.has(id) or Shop.CATALOG.has(id) or not fields(record,["name","slot","weight","attack","guard","price","art"]):return false
	if record.slot not in ["weapon","body"] or int(record.weight)<=0 or int(record.price)<0 or not ResourceLoader.exists(str(record.art)):return false
	Party.EQUIPMENT[id]=record.duplicate(true);return true
static func register_antique(id:String,record:Dictionary)->bool:
	if not valid_id(id) or Shop.CATALOG.has(id) or Party.GOODS.has(id) or Party.EQUIPMENT.has(id) or not fields(record,["name","buy","repair","as_is","sale","description","icon","art"]):return false
	if int(record.buy)<=0 or int(record.repair)<0 or int(record.as_is)>int(record.buy) or not ResourceLoader.exists(str(record.art)):return false
	Shop.CATALOG[id]=record.duplicate(true);return true
static func register_monster(id:String,record:Dictionary)->bool:
	if not valid_id(id) or Combat.SPECS.has(id) or not fields(record,["name","hp","attack","guard","reward","kind","art"]):return false
	if int(record.hp)<=0 or int(record.attack)<0 or int(record.guard)<0 or int(record.reward)<0 or record.kind not in ["mob","mini","guardian"]:return false
	if not ResourceLoader.exists(str(record.art)):return false
	Combat.SPECS[id]=record.duplicate(true);return true
static func register_map(id:String,rows:Array,record:Dictionary,rules:Dictionary={})->bool:
	if not valid_id(id) or id=="T01" or Regions.MAPS.has(id) or not fields(record,["name","mini","guardian","mob","k","e","o","relic","owner","mechanic","mini_prompt","guardian_prompt","mini_alt","guard_alt","clue","requires","spawn"]):return false
	if rows.size()<3 or rows.size()>256 or not rows[0] is String:return false
	var width:int=rows[0].length()
	if width<3 or width>256:return false
	for row in rows:
		if not row is String or row.length()!=width:return false
	var spawn=record.spawn
	if not spawn is Array or spawn.size()!=2:return false
	var x:int=int(spawn[0]);var y:int=int(spawn[1])
	if x<0 or x>=width or y<0 or y>=rows.size() or rows[y].substr(x,1)!="S":return false
	for key in ["mini","guardian","mob"]:
		if str(record[key])!="" and not Combat.SPECS.has(record[key]):return false
	if not record.requires is Array:return false
	var reserved:Array=builtin_story()
	for map_id in Regions.DESC:
		for field in ["k","e","o"]:
			var v:String=str(Regions.DESC[map_id].get(field,""))
			if v!="" and not reserved.has(v):reserved.append(v)
	var own:Array=[]
	for field in ["k","e","o"]:
		var v:String=str(record[field])
		if v=="" or not valid_id(v) or reserved.has(v) or own.has(v):return false
		own.append(v)
	for kind in rules:
		if not kind in ["inspect","gate","mini","guardian"] or not rules[kind] is Callable:return false
	Regions.MAPS[id]=rows.duplicate();Regions.DESC[id]=record.duplicate(true)
	if not Regions.DESC[id].has("theme"):Regions.DESC[id].theme=Color.WHITE
	Regions.EXTENSION_RULES[id]=rules.duplicate();return true
static func register_story(id:String,meta:Dictionary,handler:Callable)->bool:
	if not valid_id(id) or EXTRA_STORY.has(id) or not handler.is_valid():return false
	if id in builtin_story():return false
	EXTRA_STORY[id]={"meta":meta.duplicate(true),"call":handler};return true
static func register_play(id:String,label:String,handler:Callable)->bool:
	if not valid_id(id) or EXTRA_PLAY.has(id) or label.is_empty() or not handler.is_valid():return false
	EXTRA_PLAY[id]={"label":label,"call":handler};return true
static func trigger_story(id:String,game)->bool:
	if not EXTRA_STORY.has(id):return false
	return bool(EXTRA_STORY[id]["call"].call(game))
static func trigger_play(id:String,game)->bool:
	if not EXTRA_PLAY.has(id):return false
	return bool(EXTRA_PLAY[id]["call"].call(game))
static func builtin_story()->Array:
	var ids:Array=["PHOTO_READY","NORTH_STOPPED","INNER_GALLERY","FINAL_READY","LIN_TESTIFIES","HE_FIRST","BELL_PRIVACY","MASK_GUEST_RELEASED","ENDING","POSTGAME","DRUM_DESTROYED","ORIGINAL_REPLAYABLE","PUBLIC_WOOD_HANDS","AIR_CACHE","V2_BILL","V2_LETTER","V2_ARRIVED","V2_BOWL","V2_OPEN","V2_DEPARTURE_KIT","V2_TRUTH","V2_RESCUE_READY","V2_RESCUE_RETURNED","V2_ENDING","V2_POSTGAME","V2_KUNLUN","V2_G01","V2_G02","V2_G03","V2_SAFE_N02","V2_SAFE_N04","V2_SAFE_N07","V2_SAFE_N09"]
	for i in range(1,7):
		ids.append("K%02d"%i);ids.append("E%02d"%i);ids.append("O%02d"%i);ids.append("RETURNED_T%02d"%i)
	ids.append("RETURNED_T01_REVISIT")
	for j in range(7,13):ids.append("RETURNED_T%02d"%j)
	for i in range(1,5):ids.append("G%02d"%i)
	return ids
static func catalog()->Dictionary:
	var poi:Array=[]
	for region in preload("res://tomb_extensions.gd").PLAN:
		var plan:Dictionary=preload("res://tomb_extensions.gd").PLAN[region]
		var keys:Dictionary={}
		for group in ["marks","clues","hidden","rewards"]:
			for key in plan.get(group,{}):keys[key]=true
		for key in keys:poi.append(str(region)+"/"+str(key))
	var relic:Array=[];var evidence:Array=[];var main_clue:Array=[];var sounds:Array=[]
	for i in range(1,7):
		relic.append("O%02d"%i);evidence.append("E%02d"%i);main_clue.append("K%02d"%i)
	for i in range(1,19):sounds.append("%02d"%i)
	var storyline:=builtin_story()
	for id in Regions.DESC:
		var d:Dictionary=Regions.DESC[id]
		for field in ["k","e","o"]:
			var v:String=str(d.get(field,""))
			if not v.is_empty() and not storyline.has(v):storyline.append(v)
			if not v.is_empty():
				if field=="k" and not main_clue.has(v):main_clue.append(v)
				elif field=="e" and not evidence.has(v):evidence.append(v)
				elif field=="o" and not relic.has(v):relic.append(v)
	var doors:Array=[]
	for i in range(1,10):doors.append("N%02d"%i)
	return {"door":doors,"poi":poi,"relic":relic,"evidence":evidence,"main_clue":main_clue,"sfx":sounds,"map":["T01"]+Regions.MAPS.keys(),"character":Party.PEOPLE.keys(),"item":Party.GOODS.keys(),"equipment":Party.EQUIPMENT.keys(),"antique":Shop.CATALOG.keys(),"monster":Combat.SPECS.keys(),"story":storyline+EXTRA_STORY.keys(),"skill":Party.PEOPLE.keys(),"play":["explore","battle","town","workshop","barter","hearing","sluice"]+EXTRA_PLAY.keys()}
static func stable_catalog()->Array[String]:
	var out:Array[String]=[]
	for group in catalog():
		for id in catalog()[group]:out.append(group+":"+str(id))
	out.sort()
	return out

```

## `project/data/02_人物势力和六墓索引.json`

```json
{
  "project": "盗墓笔录",
  "volume": "第十三声",
  "version": "1.0",
  "scope": "首卷世界观提案与叙事条件，不是运行时脚本或数值表。",
  "timeline": [
    {
      "section": "B01",
      "entries": {
        "承川元年至九年　距今七百零二至六百九十四年": "晏朝以回川运粮，峡中挽舟常要数百人隔着雨雾同时使劲。石工发现，湿润的黑砂填进铜槽，能留住锤击的节拍。皇后陶照主持修成第一座回声闸，工人可以靠前一班留下的号子摸黑交班。她去世后，陪葬的十二尾铜鱼还刻着工人的名字。",
        "承川十三年　距今六百九十年": "大水冲散一班夜工。隔日，受伤的工人在同一段号子中重新站起来，双手磨穿也没停。医官虞辛请命封砂。掌印使裴奉在折子上写了八个字，“能免逃役，可省重征”。此后每班十二人，开工前必须亲口应到。",
        "承川十九年　距今六百八十四年": "五月初六，晏昭帝容璟病死于行台。初八，内廷取出他生前演练封闸的旧令，令十二名演练过的值役重做关门动作，合上东泄门。水改道下城，保住了皇陵和官仓。史官记下八百四十一户的迁失，人数无从核定。皇帝在官修史书上的死期，是秋汛过后的八月十六。",
        "承川二十年　距今六百八十三年": "裴奉想让以后每一次危局都能由先帝“亲裁”。工师岑九、医官虞辛和史官闻白各留下了制止它的一道工序。守祠人温迟断了北峡传动，带着口供留在山里。后世把这场封存说成皇帝炼成了长生药。"
      }
    },
    {
      "section": "B02",
      "entries": {
        "初四，黄昏前": "白芦公学带十二个学徒去沉灯浦认旧水尺，沈鹤年领队，归舟号的陆荷掌船。渡船临时替河务局拖一艘载砖的平驳，钢缆共用岸上一对旧轮。突来的山洪截断回程，十四人被困在皇陵外工台。",
        "掌灯时分": "水已漫过木栈桥，只有一条古代交班廊通往高处。沈鹤年用旧图试出点名的顺序，拿壁柜里一套可重用的铜鱼，让十二个学徒逐一应声，让他们依次站上十二块踏板。十二道相连的门板同时抬起。孩子们在副拍里排队走过廊桥，沈砚排最后。",
        "第一根缆绷断以后": "平驳被水推横，拖缆咬住门轮。陆荷割开第二根缆，驳船冲垮下街三间空货棚。门轮脱困，最后两人过了门。回弹的铁臂砸住陆荷。沈鹤年原已到了安全一侧，又把工具箱塞给沈砚，独自折回。",
        "后半夜": "十二名学徒全数生还，两名成人失踪。沈砚把装着工具的木箱寄存在渡棚，回到铺里，铜鱼还攥在手里。沈兰舟把鱼锁进抽屉。沈鹤年在内廊守着陆荷直到她断气，随后切开本地传动，阻止失控的闸门反复开合。退路塌了。"
      }
    },
    {
      "section": "B03",
      "entries": {
        "失踪次日": "沈鹤年靠工台内侧的气井活到次日清晨。他把最后一张工票写满，塞进上行的空心递筒，想送到外面的检修屋。递筒卡在石弯里。他死于伤势和失温，遗骨留在内侧检修龛。陆荷的遗骨仍在另一端的缆轮下。",
        "两个月后": "归舟号东家陆衡为保住船行，认下“女儿擅自割缆，致货棚尽毁”。若承认自己批准超额拖驳，整行二十七户船工都会失去饭碗。赔付榜只写三家财主的损失。公学孩子说的“她救了人”，被办事员另誊到没人翻的慰问册里。",
        "六年间": "沈兰舟按月付渡棚的保管钱，木箱随棚子改建被封进地台。陆衡请人收集水下的残铜，从露过水面的检修窗取走便携副筒。他在一段混乱的喊声里听见女儿说“我割的”，又听见少年沈砚说“还差一个”。他认定只要让十二个人当众走一遍，就没有人还能说她临阵弃船。",
        "新历二十四年，九月十七": "陆衡租下泵房，为赶在赔付榜迁入新祠前翻案，他趁枯水清淤，将出水的点名钟挂到打捞船的试音架上，用旧鼓重接水槽。钟腹里藏着唱名副簧。铜钟一响，河街十二个旧役先后伸出手。渡棚也在清拆，守棚人照七年的收据将箱子送回。"
      }
    }
  ],
  "rules": [
    {
      "section": "B04",
      "entries": {
        "一　留声有边界": "回砂是回川深层的黑色矿砂，干时松散，见河水会顺着铜槽排成细线。槽接上簧片，簧片受力才会留下紧邻的声音与动作。离开槽的房间没有记录，死者的想法也没有记录。铜器再旧，里面没有砂，便不会自己说话。",
        "二　重放要有载体": "湿砂贴住带节拍的铜面，能使同槽留下的声段重现。镜室的薄砂还会在亮面显出残影。一个槽位只能重放一段连续动作。换槽、掐头、抽掉中段都做得到，凭空编一个新字、预见未来、把死者叫来回答新问题都做不到。",
        "三　能传过去的只有拍子": "接力鼓能把启停信号送到另一座遗址，声音、图像和人的记忆都留在原槽。下一处若有对应的副槽，可按相同拍子播放本地副本。薄筒可在同一根轴上并排留存，后来再分送各室。没有副本，远端只会响一声空拍。",
        "四　黑砂不认识血缘": "回砂盯住的是曾经留下的答声和手上的动作。能开第一道门的人很多，能听见自己少年声音的人只有当年那十二个。主角会修东西，认得祖父的手艺，所以能比旁人更快找出换过的铆钉。"
      }
    },
    {
      "section": "B05",
      "entries": {
        "记名与三拍": "必须先在接通的鱼牌上亲口应到，并随副拍实际做过动作，才会留下能牵动本人的役印。鱼牌和点名轴各录一份。丢掉鱼牌也抹不掉轴里的记录。陌生人听见只能受惊，听力受损者也可能经脚下铜板感到节拍。",
        "为什么现在能救": "旧人要在正在共振的地面或水中才会受到牵引。断拍后主动权立即回来，下一次重新从第一拍起算。第一次点名被船底再次磕岸打断。沈砚隔着干木凳听见答声，没有一起走下河。镇民转去公学躲避，那里地板下没有铜槽。",
        "为什么还要上山": "截断沉灯浦的试音支路能保住眼前的街口。北峡主鼓仍可经旧码头的另一条干线发动全镇公演。沈砚要找出谁接的线，还要让那一批被记过名的人今后能回河边生活。洗掉十二格主轴役印、毁掉总驱动或彻底隔离两者都能解除远程威胁。"
      }
    },
    {
      "section": "B06",
      "entries": {
        "活物": "药谷有沿温槽取暖的蛇群，漂木上有追逐尸油灯蛾的鱼。活物会饿、会躲光、会护巢。打碎一面铜镜不能杀死整窝蛇。重访看得见迁巢留下的蛋壳。玩家赶走蛇王，回来就不应再被同一条蛇堵门。",
        "役偶": "旧朝工班做的带配重、绞盘和铜脊的机械躯壳。回砂提供动作次序，落水、风轮或重锤提供力气。失去动力后只剩普通障碍。遇上没有腿的摆渡偶，要先找它的活动半径。躲到轨道外，便能观察它究竟在替谁拉船。",
        "照影": "亮面上反复显出的动作，无法单独伤人。影子抬刀时，真正落下的可能是背后的闸板。目标提示应落在可触碰的镜框、簧片或操纵杆上。让玩家亲手把灯一偏，看到刀影留在墙上，切口却出现在另一侧的绳子上。",
        "人": "落灯社的散盗要活着回去卖货，归舟号雇工要带走名筒。人会关门、投降、议价，也会从上次被堵的岔口换路。已放走的人可以再次碰面，已经确认死亡的人不能换一身衣服回来发任务。"
      }
    }
  ],
  "stages": [
    [
      "同一轮",
      "活人会做什么",
      "玩家看得见的应对"
    ],
    [
      "第一拍",
      "手指重摆当年的姿势，还能说话",
      "铜面起一圈砂纹，松开或隔开接触面。"
    ],
    [
      "第二拍",
      "脚步开始循旧路线，仍能被同伴拉回",
      "地面出现两道纹，可借木桥、布垫或同伴脱离。"
    ],
    [
      "第三拍",
      "在带振动的范围内强制走完已录动作",
      "三纹合拢。改控搭档断拍，或在短段结束后重新接手。"
    ]
  ],
  "profiles": [
    {
      "id": "P01",
      "entry": "沈砚，二十三岁，听瓦斋修复师",
      "detail": "沈砚十六岁那年已经会锔瓷。遇事先看东西从哪里裂，怕深水，认得不同木头浸水后的气味，也会在说谎前把桌上的杯子挪正。他记得陆荷手中有刀，还记得自己对问话人说过“是她割的”。此后七年，他没敢去陆家的船坞。\n主角的能力随经历长出来。学会对齐分轨后能听懂重叠的喊声，学会识别补镜后能拆穿赝影。玩家决定他肯承认多少、愿把证据交给谁。显示名可自定，旧账上仍签沈砚，家里永远叫小满。",
      "section": "C01"
    },
    {
      "id": "P02",
      "entry": "沈鹤年，失踪时六十三岁，修闸匠出身",
      "detail": "他把下墓的事记在修理簿背面，整幅路线拆开另藏。习惯用左手画圈，欠人钱就把圈留一道口。七年前他明知道旧器会牵手，仍拿学徒们去试门。他救下人，也留下了后患。这件事他亲手写在最后一张工票上。",
      "section": "C01"
    },
    {
      "id": "P03",
      "entry": "沈兰舟，四十六岁，掌柜",
      "detail": "沈砚随母姓，父亲早年病逝。兰舟会记每一笔坏账，不愿让孩子把失踪的人养成神仙。她只知道父亲回去前说了一句“我欠她一趟”，从没听见他许诺能回来。她用青铅笔替残卷校过尺寸，玩家一度会以为那是另一个盗墓人的字。",
      "section": "C01"
    },
    {
      "id": "P04",
      "entry": "乔苇，二十五岁，掌舵人",
      "detail": "当年排在沈砚前面，第十一个应到。她认出自己的鞋印在新泥上走了两遍，才承认最近不敢沾水。她想要回掌船资格，最怕别人拿“受过役”替她决定余生。她能提前指出哪条水线会回涨。若她受牵制，玩家能用她留的白桨断开铜板。\n她叫沈砚“沈师傅”，两人吵过架才重新叫小满。即使她信任沈砚，也从未同意在公秤棚重演当年。",
      "section": "C02"
    },
    {
      "id": "P05",
      "entry": "温绫，二十八岁，照相师",
      "detail": "她的父亲替赔付会裁过那张割缆照。她以为父亲收了钱，直到看到旧底片边缘有两只扶住相机的手，才知父亲当时也被人挟持。她想保住照相馆，又知道公示原片会让所有旧客户生疑。她能固定一次镜室光位，独行则用台架。",
      "section": "C02"
    },
    {
      "id": "P06",
      "entry": "桑照，三十二岁，药谷送药人",
      "detail": "他背一口装着二十抽屉的小木箱，只有十九只装药。空的一只替离乡的病人带家书。他相信人有权烧掉自己的旧声，愿意翻译虞辛留下的洗砂记。玩家若私放过别人的遗言，他仍会救人，却不再替你说情。",
      "section": "C02"
    },
    {
      "id": "P07",
      "entry": "陆衡，五十二岁，归舟号东家",
      "detail": "他曾签过两张怕人看见的纸。第一张准许超额拖驳，第二张认定陆荷擅自毁货。现在他把刻有女儿名字的船板装在卧室窗外，天一亮，影子就落在他枕头上。\n他要在赔付榜入祠那天，让十二个人当众做一遍过门动作，配上女儿割缆的影像。镇上人信自己的眼睛，没几个人肯信被他买过的账房。他愿赔钱、愿坐牢，却一直没问过那十二个人愿不愿意。",
      "section": "C03"
    },
    {
      "id": "P08",
      "entry": "陆荷，遇难时二十四岁，领船工",
      "detail": "她总能记住乘客穿的鞋，喜欢拿点名开玩笑。公学每次上船唱完名，她也拖着长音应一句“到”，惹一船人笑。她只有一把下钩用的短刀，刀柄刻着“来回”。从第一墓就能见到她补过的红篓把。\n事故里她确实割了缆。最后一声答到留在旁边记工的宽簧上。她没有拿过鱼牌，也没有被记成第十三名役工。",
      "section": "C03"
    },
    {
      "id": "P09",
      "entry": "杜秉文，三十九岁，河务局稽核",
      "detail": "他的理想是有一批绝不会在洪水前逃跑的工人。他替陆衡打通运输，条件是事后交出空白名筒。把他从台上扳倒要靠调运单、试工文书和一位愿意作证的役工。就算证据不足，玩家仍可让他拿不到能用的设备。",
      "section": "C03"
    },
    {
      "id": "F01",
      "entry": "归舟号",
      "detail": "二十七户人靠它吃饭。陆衡给得出船、绞盘和工钱，叫不动药谷人替他洗掉私藏的声段。普通船工有的愿意翻案，有的只怕船行再吃一次官司。船工倒戈时先解缆撤船，少有人肯为东家卖命。",
      "section": "C05"
    },
    {
      "id": "F02",
      "entry": "河务局北段",
      "detail": "杜秉文借汛前巡检之名给名筒盖过公章。局里也有真正在修水道的人。若玩家交出私调证明，工程师会拆掉私接线，保留能用的泄水车。避开整座官署全员变脸的处理。",
      "section": "C05"
    },
    {
      "id": "F03",
      "entry": "药谷守簿人",
      "detail": "守簿人替乡里留存逝者准许留下的几句家话。族内有人主张全烧，有人靠替人听遗言糊口。桑照只担保玩家可以进谷，想借洗砂台，须先解决病屋夜间响起的错误召唤。",
      "section": "C05"
    },
    {
      "id": "F04",
      "entry": "落灯社",
      "detail": "靠收购墓货、转卖消息过活，分成看谁带货出来。领头的石七最怕有主之物砸手里。他能提前卖给你一张假路线，也能在你拿出原契后替你找出造假的人。欠他的账以修器劳务偿还，不会扣走剧情道具。",
      "section": "C05"
    },
    {
      "id": "F05",
      "entry": "白芦乡约所",
      "detail": "谁家得赔、谁能进祠、谁能留席，都绕不过这张桌子。乡约所能改正公开的旧榜，不能替个人同意公开遗言。先在客栈传遍故事再拿证据来，镇民会记住自己先听到的那个版本。",
      "section": "C05"
    }
  ],
  "roster": [
    {
      "order": 1,
      "name": "贺满仓",
      "location": "榆钱渡剃头铺",
      "moment": "第一拍把热毛巾叠成四角。先拉他，晚饭后他来帮你补名册。"
    },
    {
      "order": 2,
      "name": "赵禾",
      "location": "公学代课",
      "moment": "把学生挪到木楼上。她保着十二人的原始签到纸。"
    },
    {
      "order": 3,
      "name": "韩春",
      "location": "米厂过秤",
      "moment": "记得砖驳超了几格吃水。怕丢活，只肯指给你看。"
    },
    {
      "order": 4,
      "name": "田双",
      "location": "下街裁缝",
      "moment": "缝过篓把上的红布。她想把它交还陆家。"
    },
    {
      "order": 5,
      "name": "胡小乙",
      "location": "夜渡挑夫",
      "moment": "听见拍子就抓空绳。他愿意演示一次，但只肯在干地上。"
    },
    {
      "order": 6,
      "name": "罗伊",
      "location": "纸扎铺",
      "moment": "给两位失踪者各扎一条船。她不同意把自己画进公示图。"
    },
    {
      "order": 7,
      "name": "林厚",
      "location": "归舟号机工",
      "moment": "认得调运单上的私章，可同意出面指认杜秉文。"
    },
    {
      "order": 8,
      "name": "冯玉",
      "location": "晒场记工",
      "moment": "她在安置所把汤碗按旧座次排好，缺席的人也有碗。"
    },
    {
      "order": 9,
      "name": "许川",
      "location": "电报房",
      "moment": "截下过送错地址的试放电报。可证第二条线路仍通。"
    },
    {
      "order": 10,
      "name": "魏小棠",
      "location": "乡约所抄工",
      "moment": "抄过慰问册，能指出旧卷里被粘住的折页。"
    },
    {
      "order": 11,
      "name": "乔苇",
      "location": "榆钱渡",
      "moment": "过门前回头向沈砚伸出右手。重演时仍会做这个动作。"
    },
    {
      "order": 12,
      "name": "沈砚",
      "location": "听瓦斋",
      "moment": "最后一声少年应答。答完又说了一句“还差一个”。"
    }
  ],
  "tombs": [
    {
      "id": "T01",
      "name": "水下皇陵",
      "pages": [
        23,
        24
      ],
      "prerequisites_all": [],
      "setting": "沉灯浦的陶后陵　水线、气室与第一场点名",
      "entry": "水退了半尺，墙上那排刻着孩子身高的线，忽然全都到了我的头顶。",
      "progression": "从拴马石下到倒置的渡亭，听气眼的断续吐泡，寻找可换气的高龛。放低前池能走进名廊，却会灌满后池。第一次操作只淹一面墙上的灯，让人先看清代价。中段要借后池浮起的棺台，才能够到上层止回板。",
      "mini_boss": {
        "name": "撑篙翁",
        "description": "一具卡在环轨上的渡偶。先顶篙，再横扫，最后停下把篙从砖缝里拔出来。引它顶穿结盐的排水栅，可以省一次潜水。硬拆也能过，之后改用气龛旁的手轮放水。"
      },
      "guardian": {
        "name": "十二灯母",
        "description": "十二座女侍灯共用一台浮筒，水位抬高时逐排甩出压船的链索。玩家先认出唯一没有倒影的空灯座，借机换池，让浮筒落在支架上。最后由玩家手动插闩截停，或趁链索绷紧切开外侧传动。"
      },
      "main": {
        "id": "K01",
        "name": "双槽点名轴",
        "description": "把自己的铜鱼贴上第一槽，少年声答“到”。换成空鱼，第一槽安静，第二槽仍答“到”。这就证实当年的声音在鱼腹和轴上各存一份。十二格答声都在，最末一格旁边多了一道宽簧擦痕。原轴暂留湿壁内，玩家只取下直通打捞船的试音簧。",
        "granted_when": "截断试音支路"
      },
      "extra": {
        "id": "E01",
        "display": "E01　水尺",
        "initial": "沉灯浦后池",
        "fallback": "从气龛反拓，找韩春核对。",
        "name": "两道水尺",
        "description": "浮台下卡着船工每日描吃水的两根旧尺。事故当日，渡船只压到黄线，平驳却过了红线。按真实吃水重新拓印，韩春愿在背面按手印。拿到新尺后若没下水，可从气龛上面的检修窗反拓同一组数字。"
      },
      "relic": {
        "id": "O01",
        "unique": true,
        "name": "缺尾银鳊",
        "description": "后陵祭台有一枚尾尖朝里的银鱼，腹下刻“二闸工家用”。擦亮出售、保留原痕或交给乡约所各有一段回信。留下原痕，能在后续展柜里看见一双小手长期捏它留下的磨损。"
      },
      "quest_id": "S01",
      "visual": "水下看灯焰被玻璃罩压扁，水面看同一盏灯拉成长线。危险先给波纹和链影，再给闷响。关掉声音也能读懂。"
    },
    {
      "id": "T02",
      "name": "机关古城",
      "pages": [
        25,
        26
      ],
      "prerequisites_all": [
        "K01"
      ],
      "setting": "乌牙关的铸工城　移动街区、配重与停机顺序",
      "entry": "有人在屋檐底下画了一排小脚印。等整条街向右挪开，我才知道那是让孩子躲车用的。",
      "progression": "进城先看三户门前挂的东西。药铺的铜铃通风井，染坊的红绳通升降房，面铺的白粉能显出刚挪动过的地缝。转动中轴只换内街，外围墙上的箭头永远可信。错转可以就地退一格，不能把玩家关在两座建筑中间。",
      "mini_boss": {
        "name": "双钳巡尺",
        "description": "它沿两条垂直的尺轨夹取超出线外的物件。第一钳锁住方向，第二钳才收口。扔一块废门牌吸走一钳，或站到白粉边缘诱它夹住升降房的吊绳，街面就会偏向密室。"
      },
      "guardian": {
        "name": "负城将",
        "description": "背着半栋钟楼的施工巨偶。它先落腿固定地面，再举楼换街。打断腿闩能使它沿地沉降，代价是窄巷被楼身压住。选择把对重依次送上两肩，它会平稳跪下，留出穿堂旧路。两条路线都能进议工堂。"
      },
      "main": {
        "id": "K02",
        "name": "退拍尺",
        "description": "岑九在尺背留下两个相距七指的孔。先钉住动作轮，再让声轮往前走一格，号子就能在无人服役时放完。玩家亲手让一排没有接上役偶的铜嘴唱完工歌，学会“退拍”。两孔的距离也是固定副筒的框距。",
        "granted_when": "学会退拍并取框距"
      },
      "extra": {
        "id": "E02",
        "display": "E02　调运联",
        "initial": "乌牙关账台",
        "fallback": "拓侧板底联，回泵房配残角。",
        "name": "缺角调运联",
        "description": "近七年的新铜比旧轨亮一圈。收货联右角缺了一牙，编号“北运四七”。仅凭这个号只能追到归舟号和河务局共用的货栈。将它同旧泵房的货单残角拼上，才看得见实际经手人的签押。错过后可回议工堂从账台侧板拓底联。"
      },
      "relic": {
        "id": "O02",
        "unique": true,
        "name": "九户门牌匣",
        "description": "九枚门牌中有一枚背面刻着房东逐年减租的数目。保留排列能帮面铺后人找到城里那间代人收养孩子的灶房。打乱出售，买家会把它们配成一套虚构的将军府门禁。"
      },
      "quest_id": "S02",
      "visual": "以榫头退半寸、积尘掉落和铃锤先抬起预告整街移位。巨偶的攻击改变道路，下一回合玩家要重新找落脚点。"
    },
    {
      "id": "T03",
      "name": "万蛇墓",
      "pages": [
        27,
        28
      ],
      "prerequisites_all": [
        "K01"
      ],
      "setting": "南岸药谷的医官葬洞　热源、气流与归还遗声",
      "entry": "每一只药瓶上都写了两个人的姓名。一个是病人，一个是获准听他最后一句话的人。",
      "progression": "看蜡滴朝向辨热源，看吊穗辨风向。先把暖盘移开药柜，蛇群跟着热处走。误把两间屋的热气全抽走，低温会令旧胶开裂，药柜倒塌，玩家改从床下风道绕行。受瘴先退到有白穗的休息处，使用谷中清露散。",
      "mini_boss": {
        "name": "挂壁婆",
        "description": "一条腹侧有旧伤的攀岩大蛇。它只袭击跨过巢线的人。顺墙挪开热罐就可引它转身，或趁前扑落地解开缠尾的旧网。救它之后，追兵无法从这条墙廊悄悄跟上。"
      },
      "guardian": {
        "name": "千鳞母",
        "description": "老蛇盘在恒温水槽上，两侧成百小蛇在换气时同时扬头。玩家先分出两条暖路，再让母蛇看到巢里的幼蛇，整窝便会迁往温洞。若选择迎战，要辨认扬头虚晃、压腹横扫和咬空后的盘身间隙。杀死它能清出近路，幼蛇会散进药田。"
      },
      "main": {
        "id": "K03",
        "name": "虞辛洗砂簿",
        "description": "手书把名筒分成三层。外圈给人听，中圈标出发令顺序，内圈记谁要照做。用两只废筒做实验，先移开外圈，再单洗内圈。仍然能听见一声咳嗽，配在旁边的假手却垂下来。沈砚学会分层清役，拿到照相馆所需的显纹纸。",
        "granted_when": "学会清役并取显纹纸"
      },
      "extra": {
        "id": "E03",
        "display": "E03　试书",
        "initial": "药谷旧总阀室",
        "fallback": "守簿人交付的封套有抄件。",
        "name": "借工试书",
        "description": "有人以河工伤病问卷为名，收集一批没有填工期的应名书。桑照认得落款处一笔错字，能追回杜秉文要的第一批空筒。取走试书时不用打开任何一名病人的遗声瓶。漏拿可从守簿人交还的旧封套找回抄件。"
      },
      "relic": {
        "id": "O03",
        "unique": true,
        "name": "两姓药铃",
        "description": "铃身铸着医官和病人的姓。失主家人只愿公开一声铃，不愿旁人听里面的谈话。照做，下一次回谷会有人捎来一封口述病史。若擅自播放，得到一条指向暗门的捷径，但暂时失去桑照对公开展览的担保。"
      },
      "quest_id": "S03",
      "visual": "蛇有体温偏好和护巢范围。镜头先给蜡泪和鳞片方向，不能从一块空地上突然刷出蛇王。"
    },
    {
      "id": "T04",
      "name": "镜中迷宫",
      "pages": [
        29,
        30
      ],
      "prerequisites_all": [
        "K02",
        "K03",
        "PHOTO_READY"
      ],
      "setting": "镜山回面台　照片边缘、左右反转与被删掉的四息",
      "entry": "镜里的我伸手把灯吹灭了。我往后挪了一步，才看清那个人的袖口比我短了三寸。",
      "progression": "沿照片里反写的山门匾额找到影库。闻白的衣冠匣在最里层，每一代保管人都往台背贴一张自己的背影。亮镜留旧动作，熏黑处只照当下。移动灯罩，让同一只手先后穿过两种表面，便能确定面前的人是否还在现场。",
      "mini_boss": {
        "name": "描眉客",
        "description": "落灯社的活人，戴着半张薄铜面具，一直贴着旧巡工的残影前进。滴水会穿过影子，却会顺他的肩膀偏折。揭穿后可以追、谈或放他离开。若放人，他会在北峡退你一盏真灯。"
      },
      "guardian": {
        "name": "合面官",
        "description": "六扇镜背共用一套剪臂。照影在正面举刀，剪臂从另一扇镜的后侧伸出。按框号确认真轴，转窄光束让三面影子同时露出缺口，再锁臂。也可砸掉侧镜强过，此后只能从底稿复原一段旁证。"
      },
      "main": {
        "id": "K04",
        "name": "归舟号试放单与废轨",
        "description": "七年前，河务局让照相馆裁去割缆照右侧的门轮。七年后，陆衡借用回面台，试放从沉灯浦检修窗取出的便携副筒。为免第一轮就传出女儿的“我割的”，他在试音鼓上跳过四息，连着后面的救人喊话也被裁没了。签收人一栏是陆衡本人的笔迹。\n副筒只录到门前，缆轮背后还留着盲区。沈砚学会辨认接缝，把声段按现场同一声铁碰铁对齐。缺失的内容仍须找到真实的另一条记录。",
        "granted_when": "辨明试放单与接缝"
      },
      "extra": {
        "id": "E04",
        "display": "E04　宽边照",
        "initial": "回面台原片架",
        "fallback": "砸镜后去照相馆取接触印样。",
        "name": "宽边玻璃片",
        "description": "温绫把未裁照片放回原框。右侧有一只被绳卡住的回转轮，左侧有人攥着她父亲的手。认得轮型的人能证明割缆与开门同时发生。若侧镜已毁，照相馆保存的接触印样也能证明这一点，展柜只能放纸相。"
      },
      "relic": {
        "id": "O04",
        "unique": true,
        "name": "背脸镜",
        "description": "匣盖内有闻白六月离京时的手记。那时官府还没宣布皇帝驾崩。他记着自己最后一次进宫那天听到的“奉先帝口谕”五个字。这是第一处指向旧朝错日的线索，没收藏镜子也能从君令副本读到。"
      },
      "quest_id": "S04",
      "visual": "角色真身有脚底阴影和水痕。假影永远沿原帧走，不能突然学会追着玩家跑。低画质保留袖长、落滴和框号。"
    },
    {
      "id": "T05",
      "name": "悬空神殿",
      "pages": [
        31,
        32
      ],
      "prerequisites_all": [
        "K04"
      ],
      "setting": "双阙峡绝梁祠　风载、索桥与一个人留下的重量",
      "entry": "一百多双旧鞋供在梁上，鞋尖都朝山外。守祠人说，活人经过这里，总得留下一点重量。",
      "progression": "从风旗和倒悬铜坠判断两侧哪边在承压。把行李挂上外索，轻装通过内桥。中途必须在前进与回收旧物之间重新分配配重。单人用载砂鞋，同伴路线能分两边同时移动。旧物托管在桥头，跌落后可以取回。",
      "mini_boss": {
        "name": "挂索校尉",
        "description": "一具倒挂的修桥偶，只沿受力最大的索移动。松一边、紧一边，诱它剪开封住旧梯的烂绳。想保留绳上结记，可等阵风将它推到外梁，用摆锤使它锁进检修架。"
      },
      "guardian": {
        "name": "百履神",
        "description": "数十双配重靴依次落在桥板上，远看像一群人从崖下走来。前三排按轻重走，最后一排跟风转向。取下那双从不晃动的假鞋，将两端压平，露出鼓轴。手动把止动盘送进槽里，桥才会落到帝陵的门槛上。"
      },
      "main": {
        "id": "K05",
        "name": "双工台拓图与两条旧缆",
        "description": "绝梁祠管的是就地力鼓及分段水闸。图上标明，北峡停轮后下游检修龛可以从外门手动泄压。祠里没有七年前的完整录声。陆衡出示他带上山的副筒，残影只够辨认女儿握刀。杜秉文趁停轮带走主鼓启动柄，借公用检修梯抢先进了帝陵。",
        "granted_when": "NORTH_STOPPED 后完成沉灯浦返航，辨认两人并取母筒"
      },
      "extra": {
        "id": "E05",
        "display": "E05　初签",
        "initial": "绝梁祠运费册",
        "fallback": "归舟号账房留有同号副联。",
        "name": "陆衡的初签",
        "description": "用祠里扣下的运费册向陆衡对质，他交出同意拖驳的底单。若他闭口，可到归舟号取旧账房封存的副联。证据影响他后来怎样担责，不决定沈砚能否进帝陵。"
      },
      "relic": {
        "id": "O05",
        "unique": true,
        "name": "定风鞋",
        "description": "温迟留下的配重鞋里有他女儿的第一颗乳牙。玩家保留鞋内原砂，祠下的守桥人会把挂反的那一双重新摆正。"
      },
      "quest_id": "S05",
      "visual": "峡中禁用突然断桥的无提示死亡。第一块松板只掉砂，第二次才倾斜，最后给出抓边和回拉窗口。"
    },
    {
      "id": "T06",
      "name": "长生帝陵",
      "pages": [
        33,
        34
      ],
      "prerequisites_all": [
        "K05"
      ],
      "setting": "绝梁祠下的先帝行台　还原命令，决定谁能使用它",
      "entry": "石门后面没人守灵。十二个空凳子朝着一张公案，案上那碗黑砂还在慢慢地转。",
      "progression": "外殿是替工人补名的班房，中层是装着双份遗诏的听案堂，最深处才是容璟的棺室。尸身只剩白骨，铜制礼冠却被反复取用，内圈磨得比外面更亮。裴奉曾让披甲的传令偶戴着它，替皇帝巡过下城。",
      "mini_boss": {
        "name": "补名吏",
        "description": "它朝空凳盖印，每补入一格，就有一尊当值铜偶站起来。拆开工牌与印床，能让下一枚印落在废纸上。也可利用铜偶照旧例护送名簿的习惯，把它们集体引进侧厅。抢回启动柄后，杜秉文企图把一只空筒藏进衣内。"
      },
      "guardian": {
        "name": "千秋君",
        "description": "第一段，冠偶挥袖发号。玩家看地上板缝认出真正撞向自己的两座值役偶。第二段，十二工位同时升起，重锤分批落下。借退拍尺让重锤的动作落后号令一格，改走刚刚砸过的区域。\n最后，玩家把母筒外圈接上声轮。祖父的声音喊“跟我走”。若照做，会回到补名位。玩家可把引路灯移到空凳，让冠偶执行迎驾，或直接锁住礼冠下的传动销。冠偶跪下，听案桌露出第三条槽。"
      },
      "main": {
        "id": "K06",
        "name": "同一声铁响",
        "description": "工台轨只能看见十二个孩子，缆轮轨只见一只拿刀的手，记工宽簧收下了门外说的话。玩家按铁臂撞石的一声，把三段时间对齐。先看到缆线咬住门轮，再看到陆荷割缆。绳头弹走，门轮重新转动，乔苇的手才够到沈砚。",
        "granted_when": "听案桌三轨复原"
      },
      "extra": {
        "id": "E06",
        "display": "E06　三日拓",
        "initial": "帝陵三个日期原件",
        "fallback": "终局前回听案堂，边室保留可拓石记。",
        "name": "三日拓",
        "description": "御医封棺牍记五月初六，雨闸令记初八，发丧榜记八月十六。拓全三处，便能单独展出旧朝案。"
      },
      "relic": {
        "id": "O06",
        "unique": true,
        "name": "无字玉玺",
        "description": "另有一枚无字玉玺，底下的字都在可换的铜板上。拿去估价，石七第一回当着你说，这件东西他不敢收。"
      },
      "quest_id": "S06",
      "visual": "这里的胜负取决于能否分清人、命令和动力。终局选择另行确认，最后一次攻击不能替玩家选结局。"
    }
  ],
  "optional_stories": [
    {
      "id": "S01",
      "title": "谁付了第十四碗",
      "story": "替俞婆补青碗，查公学汤账，找到碗底夹着的半枚船钱。陆衡当晚替女儿付过席钱，次日却坚持她下落不明。让他自己对俞婆解释，或把钱放回碗底。后来在祠里，他会主动开口，或先等别人叫他。"
    },
    {
      "id": "S02",
      "title": "面铺没人来认",
      "story": "依门牌匣顺序走到旧灶房，看出九户孩子都在同一面墙上量身高。匣已转手，可用出手时留下的拓纸。替后人改掉“绝户”的展签，钟楼下会多一排孩子画的门。"
    },
    {
      "id": "S03",
      "title": "只许听一声",
      "story": "一位母亲同意把药铃借给沈砚，只准响一声。旁边的药瓶却能说出密道方位。守约的人能从家书读到另一条路线，失约的人可主动说明并补救。终局展柜按家属实际允许的范围陈列。"
    },
    {
      "id": "S04",
      "title": "背影照",
      "story": "找到温绫父亲最后一张自拍，照片里只照到肩膀。把底片左右两边各洗一次，可以拼出站在他身后那人的制服袖口。是否公开由父女商量，玩家能决定要不要做一张副本交给乡约所。"
    },
    {
      "id": "S05",
      "title": "鞋里半两砂",
      "story": "守桥人坚持父亲的鞋轻了。拿配重簿对出半两误差，发现一只纸折的小船。把纸船送回孩子手里，北峡返程多一段不收费的渡船。也能按原样放回，保留她与父亲的一个秘密。"
    },
    {
      "id": "S06",
      "title": "下城第八百四十二户",
      "story": "史官写了八百四十一户，碑背多了一位没有门牌的婆婆。查清她借住在女儿家。新碑可以按户刻，也可以加刻未另立户者的姓名。这个决定会改变片尾镜头停在哪一行。"
    }
  ],
  "shop_case": "A07 / A08 七面失镜，独立于六件代表旧物和六条墓区故事。"
}
```

## `project/data/03_剧情状态与结局条件.json`

```json
{
  "semantics": "all 全部满足，actions 只在 FINAL_READY 下可选且互斥。补取地点不能重复计数。",
  "flags": {
    "PHOTO_READY": "同时拥有K02及K03后回店复原底片",
    "NORTH_STOPPED": "完成T05守墓者后北峡停轮，尚未返航",
    "INNER_GALLERY": "NORTH_STOPPED 后重回沉灯浦检修龛，辨认两人并取得母筒，同时授予K05",
    "FINAL_READY": "取得K06后创建独立存档，允许回访",
    "LIN_TESTIFIES": "林厚自愿出面",
    "HE_FIRST": "先拉贺满仓",
    "BELL_PRIVACY": "药谷授权状态只影响人情和展签",
    "K01": "截断试音支路",
    "E01": "E01　水尺",
    "K02": "学会退拍并取框距",
    "E02": "E02　调运联",
    "K03": "学会清役并取显纹纸",
    "E03": "E03　试书",
    "K04": "辨明试放单与接缝",
    "E04": "E04　宽边照",
    "K05": "NORTH_STOPPED 后完成沉灯浦返航，辨认两人并取母筒",
    "E05": "E05　初签",
    "K06": "听案桌三轨复原",
    "E06": "E06　三日拓"
  },
  "order": [
    [
      "T01",
      "T02",
      "T03",
      "T04",
      "T05",
      "T01_REVISIT",
      "T06"
    ],
    [
      "T01",
      "T03",
      "T02",
      "T04",
      "T05",
      "T01_REVISIT",
      "T06"
    ]
  ],
  "extra_steps": {
    "T04": "入场前先完成 PHOTO_READY",
    "T01_REVISIT": "只走检修龛，不重打灯母。",
    "T06": "核对 K05 和 INNER_GALLERY。"
  },
  "actions": [
    {
      "id": "G01",
      "action": "毁掉总鼓",
      "name": "河上无声",
      "result": "总鼓和已装入的母筒一并损毁，拓本与零散旧声还在。",
      "all": [
        "FINAL_READY"
      ],
      "second_confirmation": false
    },
    {
      "id": "G02",
      "action": "清役后私下归还",
      "name": "给你留座",
      "result": "每人拿回个人声段，旧榜加争议注记。",
      "all": [
        "FINAL_READY"
      ],
      "second_confirmation": false
    },
    {
      "id": "G03",
      "action": "清役后公开听案",
      "name": "白芦新榜",
      "result": "旧榜改刻，个人录声不上公堂。",
      "all": [
        "FINAL_READY",
        "E01",
        "E04",
        "E05"
      ],
      "second_confirmation": false
    },
    {
      "id": "G04",
      "action": "重接后强行公演",
      "name": "满堂应到",
      "result": "旧榜改刻，强演被记作一次新的侵害。",
      "all": [
        "FINAL_READY"
      ],
      "second_confirmation": true
    }
  ],
  "independent": [
    {
      "result": "杜秉文立案调离",
      "all": [
        "E02",
        "E03",
        "LIN_TESTIFIES"
      ],
      "otherwise": "停用试工计划，留任"
    },
    {
      "result": "府馆单开旧朝展",
      "all": [
        "E06"
      ],
      "otherwise": "不单开展"
    }
  ],
  "g04_people": {
    "always": [
      11,
      12
    ],
    "if_true": {
      "HE_FIRST": 1,
      "LIN_TESTIFIES": 7
    },
    "wooden_hands": "12 减现场受役人数"
  },
  "checklist": [
    [
      "进度",
      "可以写进笔录",
      "仍然只能写成疑问"
    ],
    [
      "开柜后",
      "铜鱼受潮发声，贺满仓会被拉动。",
      "祖父此刻是否活着？受影响的人是否只有旧同学？"
    ],
    [
      "K01",
      "鱼、轴双录，试音支路已经切断。",
      "谁接过试音簧？末格宽痕指什么？"
    ],
    [
      "仅 K02",
      "能分离命令与动作，货栈有新铜。",
      "单据不全，尚不能指认出资人。"
    ],
    [
      "仅 K03",
      "可单洗内圈，空筒有被人征用的迹象。",
      "不知道镜框尺寸，也不能复原原片。"
    ],
    [
      "K02 与 K03",
      "显纹纸、框距齐备，回店合照片。",
      "仍不知道是谁签的试放单。"
    ],
    [
      "K04",
      "认出试放人、旧照片裁口和新的四息空段。",
      "割缆时门后到底发生了什么？"
    ],
    [
      "北峡已停轮",
      "可返沉灯浦开检修龛，陆荷确实握刀。",
      "握刀不等于知道动机。不可在此发结局。"
    ],
    [
      "K05",
      "完成返航，找回两位失踪者，保管母筒。",
      "第十三声说了什么？哪一天的圣旨有效？"
    ],
    [
      "K06",
      "完成三轨复原，确认救人因果及旧朝错日。",
      "处置权交给玩家。旁证影响公示与追责。"
    ]
  ]
}
```

## `project/data/04_章节与正文.json`

```json
[
  {
    "id": "A01",
    "unit": "入卷",
    "page": 3,
    "title": "白芦渡的第十三声",
    "lead": "可公开　开场独白",
    "body": [
      {
        "kind": "quote",
        "data": "祖父失踪的第七年，河里捞上来一口钟。钟里的人挨个儿点名，点到我时，我用两只手捂紧了嘴。"
      },
      {
        "kind": "quote",
        "data": "“到。”"
      },
      {
        "kind": "quote",
        "data": "是我十六岁那年的声音。从柜台最底下那只卡死了七年的抽屉里传出来的。"
      },
      {
        "kind": "sub",
        "data": "天刚亮，先把铺子守住"
      },
      {
        "kind": "para",
        "data": "河街挤满了看热闹的人。捞钟的船刚碰到岸，隔壁剃头铺的伙计便放下热毛巾，一脚踩进了河里。有人拽他，他就两手往前平伸，像要扶着一道只有他看得见的栏杆。"
      },
      {
        "kind": "para",
        "data": "母亲在楼上喊你把旧账抬高。你可以先撬抽屉，也可以翻过柜台去拉人。两件事最终都能办成，但先救下的伙计会记得你。当晚，他会来帮你辨认钟里排在你前面的十一个人。"
      },
      {
        "kind": "sub",
        "data": "你是做什么的"
      },
      {
        "kind": "para",
        "data": "你叫沈砚，乳名小满，二十三岁。白芦镇上，别人拣到破东西来找你拼，拣到值钱的东西来找你估价，拣到不该有的东西，等天黑了才来敲后门。今夜，有人抬来了你祖父的工具箱。锁好好地扣着，箱底还在往外漏河沙。"
      },
      {
        "kind": "note",
        "data": "七年前，十二个人从那道陵门里走了出来。你是最后一个。那时候门槛还在水面上。"
      }
    ]
  },
  {
    "id": "A02",
    "unit": "入卷",
    "page": 4,
    "title": "开柜以后，先追哪一条线",
    "lead": "制作组内页　以下含全部真相、失败分支与结局",
    "body": [
      {
        "kind": "sub",
        "data": "一句话说清这场冒险"
      },
      {
        "kind": "para",
        "data": "修复师沈砚要救下同船旧友，查清祖父为何折返河底。在六处被当地人统称为“墓”的遗址里，他发现一套能叫活人重做旧事的水工装置。有人想借它替女儿洗清冤屈，另一些人正等着买下发号施令的权力。"
      },
      {
        "kind": "sub",
        "data": "四个问题，分四次回答"
      },
      {
        "kind": "table",
        "data": [
          [
            "问题",
            "最早能确认的事实"
          ],
          [
            "抽屉里是谁",
            "水下皇陵能证明，铜鱼留住了沈砚当年的答声。此时还没有谁下令试放的凭证。"
          ],
          [
            "谁在操纵点名",
            "机关古城能认出新铜。镜中迷宫里，把剪接处和有签名的试放单对上，才能指认陆衡。"
          ],
          [
            "七年前谁割了缆",
            "悬空神殿能看清陆荷握刀，长生帝陵把前后动作接全，才能解释她为什么割。"
          ],
          [
            "人能不能从墓里回来",
            "最晚到帝陵，玩家亲自让祖父回答一个新问题。重复的旧回答和一张工票各给出一半结论。"
          ]
        ]
      },
      {
        "kind": "sub",
        "data": "整卷的情感落点"
      },
      {
        "kind": "para",
        "data": "开场最想听到的是祖父叫自己一声。到最后，玩家得亲手决定要不要让这个声音永远停下来。桌面上始终留着祖父那把短了一指的木尺。无论声音还在不在，它都能用来修下一件东西。"
      },
      {
        "kind": "note",
        "data": "本稿将时代、地名、人物与终局作为可修订的首版设定。六处遗址、祖父残卷、古董铺和手动探索贯穿全卷。"
      }
    ]
  },
  {
    "id": "A03",
    "unit": "世道",
    "page": 5,
    "title": "新历二十四年的回川",
    "lead": "人间底色　虚构近代，水陆并行的栖川府",
    "body": [
      {
        "kind": "sub",
        "data": "常人眼里的世界"
      },
      {
        "kind": "para",
        "data": "从府城到白芦，先坐半日窄轨火车，再坐一程拖着煤烟的客轮。站台卖昨日的晚报和蜡纸包的藕饼，船上的告示却用两套年号。新历用了二十四年，乡里买卖老宅仍要看旧朝契尾。几百年前的晏朝更远，离镇民最近的遗物，是码头上磨得发亮的几级旧石阶。"
      },
      {
        "kind": "para",
        "data": "镇上有电报房、照相馆和一台专给米厂供电的发电机。下街天黑后用油灯。过了夹山口，电线就断了。探队带手电、镁光相机、干电池和纸地图，写给母亲的字条常比人晚到两天。"
      },
      {
        "kind": "sub",
        "data": "行里人怎么过冬"
      },
      {
        "kind": "para",
        "data": "春天水涨，靠修瓷、装裱和替船行辨旧契吃饭。秋天露滩，民间的“下地人”跟着枯水去找老窑、洞葬和沉船。好年景一件铜器能换条船。坏年景一袋赝品压住铺里半年工钱。消息、赊欠和船位都有人情价。"
      },
      {
        "kind": "sub",
        "data": "谁管河，谁管坟"
      },
      {
        "kind": "para",
        "data": "河务局能停渡、调闸、封险地。乡约所保管族谱和失踪簿。府文物馆接收愿意交存的器物，却没有足够的人跑遍六地。三家各握一段记录，谁也开不出一张能进所有墓的通行证。"
      },
      {
        "kind": "note",
        "data": "画面要容得下一辆旧自行车和一乘纸轿。避开现代通信设备、全城霓虹、御剑飞行，以及把真实朝代当作本案史证的写法。"
      }
    ]
  },
  {
    "id": "A04",
    "unit": "世道",
    "page": 6,
    "title": "一条河，两张地图",
    "lead": "地理索引　图中顺序代表相对位置及干支流，路线不按比例",
    "body": [
      {
        "kind": "diagram",
        "data": "map"
      },
      {
        "kind": "sub",
        "data": "在地面认路"
      },
      {
        "kind": "para",
        "data": "北面的双阙峡分上下两层。绝梁祠架在两壁之间，山腹里埋着帝陵。水穿峡往南，在乌牙关会合西岭的支水，经白芦镇入大泽。南岸药谷把水送进下游芦湾。晴天在店门口能看见镜山，看不见北峡。"
      },
      {
        "kind": "sub",
        "data": "在地下认路"
      },
      {
        "kind": "para",
        "data": "古人另筑了六段通声水槽，沿河床逆坡分级，以铜鼓接力传递节拍。镜山管回听，药谷管洗砂。如今水路断了三截，人必须坐船、走山路或乘矿车。声槽只能带来声响，不能把人送到百里外的墓里。"
      },
      {
        "kind": "note",
        "data": "白芦往沉灯浦半日，往西岭或药谷各一至两日。回面台从镇后上山，绝梁祠需从上游换驳。帝陵只从祠后石腹进入。移动耗时是叙事尺度。"
      }
    ]
  },
  {
    "id": "A05",
    "unit": "世道",
    "page": 7,
    "title": "白芦镇的五处门面",
    "lead": "地面据点　同一条街要经得起六次归来",
    "body": [
      {
        "kind": "sub",
        "data": "听瓦斋　临水倒数第二间"
      },
      {
        "kind": "para",
        "data": "店门冲河，前柜估物，夹层藏残卷，后院搭着晒纸架。墙上挂三张祖孙合影，第三张有道水痕正好漫过祖父的鞋。沈兰舟不肯重洗照片，怕哪天又有人告诉她，那年水其实没这么高。"
      },
      {
        "kind": "sub",
        "data": "榆钱渡与公秤棚"
      },
      {
        "kind": "para",
        "data": "外乡人卖货先过公秤。秤棚墙上钉着当年的赔付名单，一块较新的木板遮住了最后两行。渡口卖汤的俞婆每天多摆一只碗。失踪者没有下葬，家属按惯例可以一直给人留座。"
      },
      {
        "kind": "sub",
        "data": "白纸巷与照相馆"
      },
      {
        "kind": "para",
        "data": "巷口扎纸人，巷尾给活人照相。店主温绫用同一张底片洗三种尺寸，给客人看相片边上多出来的东西要另收钱。她手上那本玻璃底片登记簿，后来能推翻一张拍得极清楚的假照片。"
      },
      {
        "kind": "sub",
        "data": "旧泵房与河务局"
      },
      {
        "kind": "para",
        "data": "泵房拆了两台泵，空下来的轴座被归舟号租走。门房老费每天把出入货单的反面裁成烟纸。若开头没有拿到单据，揭下他修风筝用的旧纸还能拼出一份存根。"
      },
      {
        "kind": "sub",
        "data": "镇后公学"
      },
      {
        "kind": "para",
        "data": "七年前的十二个人都在公学夜班识过字。旧教室如今当临时安置所。到第三幕，十二张长凳上谁还在坐、谁已返家，会比屏幕上的进度条更早告诉玩家自己做成了什么。"
      }
    ]
  },
  {
    "id": "A06",
    "unit": "世道",
    "page": 8,
    "title": "三件镇上人信的事",
    "lead": "风俗与误认　民间说法可以彼此矛盾",
    "body": [
      {
        "kind": "sub",
        "data": "靠岸留一位"
      },
      {
        "kind": "para",
        "data": "白芦人装船，最后一席永远搁只空篓。老人说给水鬼留的，船户说要给半路搭救的人留的。陆荷习惯在篓把上缠红布，遇到夜航落水的人，远处一眼就能看见。重返沉灯浦时，绳断了一股，乔苇会用同一只篓把沈砚拉上来。"
      },
      {
        "kind": "sub",
        "data": "听见点名，先报行当"
      },
      {
        "kind": "para",
        "data": "镇上小孩被教着回一句“我是卖糖的”，就算家里开的是棺材铺。祖父说这是旧时躲差役的把戏。真遇上回声，报假名字也救不了已经留下答声的人。用一次无伤的小误会教玩家分清习俗和规律。"
      },
      {
        "kind": "sub",
        "data": "丧席只记碗数"
      },
      {
        "kind": "para",
        "data": "回川沿岸的失踪者多。死不见尸，掌勺人只记添过几只碗，不在账上写“亡”。七年前那晚公学开了十二碗热汤，另留两碗，只有一碗的底下压了钱。压钱的人认定陆荷已经死了，却还等着沈鹤年回来。"
      },
      {
        "kind": "sub",
        "data": "声音和手势都带着家乡"
      },
      {
        "kind": "para",
        "data": "上游工匠讲尺寸，先在桌上比一下再开口。白芦人忌讳说船“翻”，谈旧案常说“那天船把底晒了”。药谷人交付长辈遗物时先问一句“这件事给谁知道”。同一具骸骨，在河务簿上是无主，在某户人家仍有座位。"
      },
      {
        "kind": "note",
        "data": "台词里的风俗要有人遵守，也要有人嫌麻烦。让镇民照常赶集、讨账、斗嘴，异常发生时才有参照。"
      }
    ]
  },
  {
    "id": "A07",
    "unit": "世道",
    "page": 9,
    "title": "听瓦斋为何有一本盗墓笔录",
    "lead": "残卷来历　封面上有两个书名，里头夹着三代人的债",
    "body": [
      {
        "kind": "sub",
        "data": "祖父做过的一桩亏心事"
      },
      {
        "kind": "para",
        "data": "新历二年，沈鹤年四十八岁，跟落灯社的上一任领头下过一次葬洞。两人以为找到一套陪葬妆奁，卖掉了里面七面小镜。来讨镜子的女人走了九十里路，掏出第八面问他，是不是还要。原来那是八户人各寄存一份的遗声匣。"
      },
      {
        "kind": "para",
        "data": "沈鹤年用两年赎回六面，最后一面跟着商船出了峡。他把这次买卖从头写下来，索性叫《盗墓笔录》。后来纸贵，工账顺着写，墓里的事倒着写。沈兰舟年轻时替他赎镜子，才学会了怎么跟拿死人抬价的人讨价还价。"
      },
      {
        "kind": "sub",
        "data": "为什么只剩残卷"
      },
      {
        "kind": "para",
        "data": "陆衡七年前想请他画出旁通的短水路。沈鹤年先拆下六张整幅墓图，交给兰舟收着，只把工作时用得上的半张水尺图留在箱里。洪水又泡掉了页角。兰舟把能认出的第一张交给儿子，余下五张全是没有地名的局部，需拿现场的门牌和器物与之相拼。"
      },
      {
        "kind": "sub",
        "data": "玩家会留下自己的第几行字"
      },
      {
        "kind": "para",
        "data": "店里有一只空镜架。温绫认出第七面小镜的木衬，能把线索追到落灯社的一份旧收货照。要不要花一大笔钱赎回、查找原主，或只把祖父卖镜的经过写进账本，由这一代人决定。找齐旧镜与阻止点名彼此独立。"
      },
      {
        "kind": "note",
        "data": "镜架是铺子里可长期追查的旧案。卷末可以结清，或保留收货照和欠账圈。它不通往隐藏的第七座主墓。"
      }
    ]
  },
  {
    "id": "A08",
    "unit": "世道",
    "page": 10,
    "title": "河面下也有一门生意",
    "lead": "行话与日常　同一件东西，三个人叫它不同的名字",
    "body": [
      {
        "kind": "sub",
        "data": "见土、见水、见灯"
      },
      {
        "kind": "para",
        "data": "白芦的下地人说一件器物“见土”，是说有人肯指认它从哪一层出来。“见水”意味着它在河上转过手，来处由谁说都难认。“见灯”是物主同意把它摆在明处。石七会把三件事混着说，沈兰舟坚持分写三栏。"
      },
      {
        "kind": "sub",
        "data": "一趟活是怎样凑起来的"
      },
      {
        "kind": "para",
        "data": "船主占一份，肯领路的占一份，认得里边东西的占一份，最后还要给没能回来的人留一份。新人最容易在最后一份上坏行规。进墓前写的分账纸到了终局还能翻出来。有些人回来以后改了价，有些人的钱最后送去了家里。"
      },
      {
        "kind": "sub",
        "data": "沽灯夜市"
      },
      {
        "kind": "para",
        "data": "每月两次，船行把收工的舢板靠在一起做摊位。纸上画了个圆圈的摊子只换不卖。玩家能用柜里一件无主旧器换到落灯社收货照，再到照相馆辨木衬，向老船主追讨当年最后一面镜。钱不够可用修理三件旧货的工契抵价。"
      },
      {
        "kind": "sub",
        "data": "七年间为什么找不回人"
      },
      {
        "kind": "para",
        "data": "过去六次枯水，沉灯浦都有人去放绳，也有人捞回过外门的碎灯。内廊被成吨的配重石压住，通往检修龛的旧图又被认成梁上的鞋架。直到今年上游山崩改了浅滩，河道清淤露出试音钟，陆衡才把手里的调运单换成了一条真路。"
      },
      {
        "kind": "note",
        "data": "可重复的生意用寻常旧货。涉及人物姓名、旧案和独一件遗物的委托，只结算一次。钱、消息和欠下的人情各自留下记录。"
      }
    ]
  },
  {
    "id": "B01",
    "unit": "旧事",
    "page": 11,
    "title": "一位皇帝死了两次",
    "lead": "古代实情　距今以新历二十四年为准",
    "body": [
      {
        "kind": "sub",
        "data": "承川元年至九年　距今七百零二至六百九十四年"
      },
      {
        "kind": "para",
        "data": "晏朝以回川运粮，峡中挽舟常要数百人隔着雨雾同时使劲。石工发现，湿润的黑砂填进铜槽，能留住锤击的节拍。皇后陶照主持修成第一座回声闸，工人可以靠前一班留下的号子摸黑交班。她去世后，陪葬的十二尾铜鱼还刻着工人的名字。"
      },
      {
        "kind": "sub",
        "data": "承川十三年　距今六百九十年"
      },
      {
        "kind": "para",
        "data": "大水冲散一班夜工。隔日，受伤的工人在同一段号子中重新站起来，双手磨穿也没停。医官虞辛请命封砂。掌印使裴奉在折子上写了八个字，“能免逃役，可省重征”。此后每班十二人，开工前必须亲口应到。"
      },
      {
        "kind": "sub",
        "data": "承川十九年　距今六百八十四年"
      },
      {
        "kind": "para",
        "data": "五月初六，晏昭帝容璟病死于行台。初八，内廷取出他生前演练封闸的旧令，令十二名演练过的值役重做关门动作，合上东泄门。水改道下城，保住了皇陵和官仓。史官记下八百四十一户的迁失，人数无从核定。皇帝在官修史书上的死期，是秋汛过后的八月十六。"
      },
      {
        "kind": "sub",
        "data": "承川二十年　距今六百八十三年"
      },
      {
        "kind": "para",
        "data": "裴奉想让以后每一次危局都能由先帝“亲裁”。工师岑九、医官虞辛和史官闻白各留下了制止它的一道工序。守祠人温迟断了北峡传动，带着口供留在山里。后世把这场封存说成皇帝炼成了长生药。"
      },
      {
        "kind": "note",
        "data": "五月初六是死亡日，初八是发令日，八月十六是发丧日。三处日期必须各有实物依据。"
      }
    ]
  },
  {
    "id": "B02",
    "unit": "旧事",
    "page": 12,
    "title": "七年前，十四个人上了工台",
    "lead": "新历十七年九月　沈砚十六岁，陆荷二十四岁",
    "body": [
      {
        "kind": "sub",
        "data": "初四，黄昏前"
      },
      {
        "kind": "para",
        "data": "白芦公学带十二个学徒去沉灯浦认旧水尺，沈鹤年领队，归舟号的陆荷掌船。渡船临时替河务局拖一艘载砖的平驳，钢缆共用岸上一对旧轮。突来的山洪截断回程，十四人被困在皇陵外工台。"
      },
      {
        "kind": "sub",
        "data": "掌灯时分"
      },
      {
        "kind": "para",
        "data": "水已漫过木栈桥，只有一条古代交班廊通往高处。沈鹤年用旧图试出点名的顺序，拿壁柜里一套可重用的铜鱼，让十二个学徒逐一应声，让他们依次站上十二块踏板。十二道相连的门板同时抬起。孩子们在副拍里排队走过廊桥，沈砚排最后。"
      },
      {
        "kind": "sub",
        "data": "第一根缆绷断以后"
      },
      {
        "kind": "para",
        "data": "平驳被水推横，拖缆咬住门轮。陆荷割开第二根缆，驳船冲垮下街三间空货棚。门轮脱困，最后两人过了门。回弹的铁臂砸住陆荷。沈鹤年原已到了安全一侧，又把工具箱塞给沈砚，独自折回。"
      },
      {
        "kind": "sub",
        "data": "后半夜"
      },
      {
        "kind": "para",
        "data": "十二名学徒全数生还，两名成人失踪。沈砚把装着工具的木箱寄存在渡棚，回到铺里，铜鱼还攥在手里。沈兰舟把鱼锁进抽屉。沈鹤年在内廊守着陆荷直到她断气，随后切开本地传动，阻止失控的闸门反复开合。退路塌了。"
      },
      {
        "kind": "note",
        "data": "十四人中只有十二名学徒留下过答声。祖父负责唱名，陆荷负责缆轮。镇上说的“第十三声”是册外的一句人声。"
      }
    ]
  },
  {
    "id": "B03",
    "unit": "旧事",
    "page": 13,
    "title": "有人替河水改过口供",
    "lead": "近代因果　谁获益，谁撒谎，什么东西留了下来",
    "body": [
      {
        "kind": "sub",
        "data": "失踪次日"
      },
      {
        "kind": "para",
        "data": "沈鹤年靠工台内侧的气井活到次日清晨。他把最后一张工票写满，塞进上行的空心递筒，想送到外面的检修屋。递筒卡在石弯里。他死于伤势和失温，遗骨留在内侧检修龛。陆荷的遗骨仍在另一端的缆轮下。"
      },
      {
        "kind": "sub",
        "data": "两个月后"
      },
      {
        "kind": "para",
        "data": "归舟号东家陆衡为保住船行，认下“女儿擅自割缆，致货棚尽毁”。若承认自己批准超额拖驳，整行二十七户船工都会失去饭碗。赔付榜只写三家财主的损失。公学孩子说的“她救了人”，被办事员另誊到没人翻的慰问册里。"
      },
      {
        "kind": "sub",
        "data": "六年间"
      },
      {
        "kind": "para",
        "data": "沈兰舟按月付渡棚的保管钱，木箱随棚子改建被封进地台。陆衡请人收集水下的残铜，从露过水面的检修窗取走便携副筒。他在一段混乱的喊声里听见女儿说“我割的”，又听见少年沈砚说“还差一个”。他认定只要让十二个人当众走一遍，就没有人还能说她临阵弃船。"
      },
      {
        "kind": "sub",
        "data": "新历二十四年，九月十七"
      },
      {
        "kind": "para",
        "data": "陆衡租下泵房，为赶在赔付榜迁入新祠前翻案，他趁枯水清淤，将出水的点名钟挂到打捞船的试音架上，用旧鼓重接水槽。钟腹里藏着唱名副簧。铜钟一响，河街十二个旧役先后伸出手。渡棚也在清拆，守棚人照七年的收据将箱子送回。"
      },
      {
        "kind": "note",
        "data": "祖父没有在七年间寄信、经商或主持新局。凡是声称最近见过他的证词，都应能追到旧影、仿字或有人说谎。"
      }
    ]
  },
  {
    "id": "B04",
    "unit": "规则",
    "page": 14,
    "title": "一把能把人留下的黑砂",
    "lead": "异象法则　所有超常现象从同一种材料出发",
    "body": [
      {
        "kind": "sub",
        "data": "一　留声有边界"
      },
      {
        "kind": "para",
        "data": "回砂是回川深层的黑色矿砂，干时松散，见河水会顺着铜槽排成细线。槽接上簧片，簧片受力才会留下紧邻的声音与动作。离开槽的房间没有记录，死者的想法也没有记录。铜器再旧，里面没有砂，便不会自己说话。"
      },
      {
        "kind": "sub",
        "data": "二　重放要有载体"
      },
      {
        "kind": "para",
        "data": "湿砂贴住带节拍的铜面，能使同槽留下的声段重现。镜室的薄砂还会在亮面显出残影。一个槽位只能重放一段连续动作。换槽、掐头、抽掉中段都做得到，凭空编一个新字、预见未来、把死者叫来回答新问题都做不到。"
      },
      {
        "kind": "sub",
        "data": "三　能传过去的只有拍子"
      },
      {
        "kind": "para",
        "data": "接力鼓能把启停信号送到另一座遗址，声音、图像和人的记忆都留在原槽。下一处若有对应的副槽，可按相同拍子播放本地副本。薄筒可在同一根轴上并排留存，后来再分送各室。没有副本，远端只会响一声空拍。"
      },
      {
        "kind": "sub",
        "data": "四　黑砂不认识血缘"
      },
      {
        "kind": "para",
        "data": "回砂盯住的是曾经留下的答声和手上的动作。能开第一道门的人很多，能听见自己少年声音的人只有当年那十二个。主角会修东西，认得祖父的手艺，所以能比旁人更快找出换过的铆钉。"
      },
      {
        "kind": "note",
        "data": "抽屉受潮，鱼腹的薄簧碰着柜脚铜包边。船上钟声透过木栈道传来，鱼才会答。把鱼垫在干布上，同一声钟只换来沉默。"
      }
    ]
  },
  {
    "id": "B05",
    "unit": "规则",
    "page": 15,
    "title": "什么时候会抢走人的手",
    "lead": "行为边界　给关卡、对白与演出共同使用",
    "body": [
      {
        "kind": "sub",
        "data": "记名与三拍"
      },
      {
        "kind": "para",
        "data": "必须先在接通的鱼牌上亲口应到，并随副拍实际做过动作，才会留下能牵动本人的役印。鱼牌和点名轴各录一份。丢掉鱼牌也抹不掉轴里的记录。陌生人听见只能受惊，听力受损者也可能经脚下铜板感到节拍。"
      },
      {
        "kind": "table",
        "data": [
          [
            "同一轮",
            "活人会做什么",
            "玩家看得见的应对"
          ],
          [
            "第一拍",
            "手指重摆当年的姿势，还能说话",
            "铜面起一圈砂纹，松开或隔开接触面。"
          ],
          [
            "第二拍",
            "脚步开始循旧路线，仍能被同伴拉回",
            "地面出现两道纹，可借木桥、布垫或同伴脱离。"
          ],
          [
            "第三拍",
            "在带振动的范围内强制走完已录动作",
            "三纹合拢。改控搭档断拍，或在短段结束后重新接手。"
          ]
        ]
      },
      {
        "kind": "sub",
        "data": "为什么现在能救"
      },
      {
        "kind": "para",
        "data": "旧人要在正在共振的地面或水中才会受到牵引。断拍后主动权立即回来，下一次重新从第一拍起算。第一次点名被船底再次磕岸打断。沈砚隔着干木凳听见答声，没有一起走下河。镇民转去公学躲避，那里地板下没有铜槽。"
      },
      {
        "kind": "sub",
        "data": "为什么还要上山"
      },
      {
        "kind": "para",
        "data": "截断沉灯浦的试音支路能保住眼前的街口。北峡主鼓仍可经旧码头的另一条干线发动全镇公演。沈砚要找出谁接的线，还要让那一批被记过名的人今后能回河边生活。洗掉十二格主轴役印、毁掉总驱动或彻底隔离两者都能解除远程威胁。"
      },
      {
        "kind": "note",
        "data": "点名以现场动作分段推进。读笔录、离开游戏、逛铺、正常回访都不会暗扣生还者。"
      }
    ]
  },
  {
    "id": "B06",
    "unit": "规则",
    "page": 16,
    "title": "让怪物在墓里活得有来由",
    "lead": "敌人谱系　先辨它靠什么动，再决定怎么打",
    "body": [
      {
        "kind": "sub",
        "data": "活物"
      },
      {
        "kind": "para",
        "data": "药谷有沿温槽取暖的蛇群，漂木上有追逐尸油灯蛾的鱼。活物会饿、会躲光、会护巢。打碎一面铜镜不能杀死整窝蛇。重访看得见迁巢留下的蛋壳。玩家赶走蛇王，回来就不应再被同一条蛇堵门。"
      },
      {
        "kind": "sub",
        "data": "役偶"
      },
      {
        "kind": "para",
        "data": "旧朝工班做的带配重、绞盘和铜脊的机械躯壳。回砂提供动作次序，落水、风轮或重锤提供力气。失去动力后只剩普通障碍。遇上没有腿的摆渡偶，要先找它的活动半径。躲到轨道外，便能观察它究竟在替谁拉船。"
      },
      {
        "kind": "sub",
        "data": "照影"
      },
      {
        "kind": "para",
        "data": "亮面上反复显出的动作，无法单独伤人。影子抬刀时，真正落下的可能是背后的闸板。目标提示应落在可触碰的镜框、簧片或操纵杆上。让玩家亲手把灯一偏，看到刀影留在墙上，切口却出现在另一侧的绳子上。"
      },
      {
        "kind": "sub",
        "data": "人"
      },
      {
        "kind": "para",
        "data": "落灯社的散盗要活着回去卖货，归舟号雇工要带走名筒。人会关门、投降、议价，也会从上次被堵的岔口换路。已放走的人可以再次碰面，已经确认死亡的人不能换一身衣服回来发任务。"
      },
      {
        "kind": "note",
        "data": "强敌出招要有动作来源、前兆、可见打断和失手后的恢复机会。残影只负责误导，真正的伤害必须能找到物理来源。"
      }
    ]
  },
  {
    "id": "C01",
    "unit": "人物",
    "page": 17,
    "title": "沈家的三种笔迹",
    "lead": "主角与家人　角色代号只供制作检索",
    "body": [
      {
        "kind": "sub",
        "data": "P01　沈砚，二十三岁，听瓦斋修复师"
      },
      {
        "kind": "para",
        "data": "沈砚十六岁那年已经会锔瓷。遇事先看东西从哪里裂，怕深水，认得不同木头浸水后的气味，也会在说谎前把桌上的杯子挪正。他记得陆荷手中有刀，还记得自己对问话人说过“是她割的”。此后七年，他没敢去陆家的船坞。"
      },
      {
        "kind": "para",
        "data": "主角的能力随经历长出来。学会对齐分轨后能听懂重叠的喊声，学会识别补镜后能拆穿赝影。玩家决定他肯承认多少、愿把证据交给谁。显示名可自定，旧账上仍签沈砚，家里永远叫小满。"
      },
      {
        "kind": "sub",
        "data": "P02　沈鹤年，失踪时六十三岁，修闸匠出身"
      },
      {
        "kind": "para",
        "data": "他把下墓的事记在修理簿背面，整幅路线拆开另藏。习惯用左手画圈，欠人钱就把圈留一道口。七年前他明知道旧器会牵手，仍拿学徒们去试门。他救下人，也留下了后患。这件事他亲手写在最后一张工票上。"
      },
      {
        "kind": "sub",
        "data": "P03　沈兰舟，四十六岁，掌柜"
      },
      {
        "kind": "para",
        "data": "沈砚随母姓，父亲早年病逝。兰舟会记每一笔坏账，不愿让孩子把失踪的人养成神仙。她只知道父亲回去前说了一句“我欠她一趟”，从没听见他许诺能回来。她用青铅笔替残卷校过尺寸，玩家一度会以为那是另一个盗墓人的字。"
      },
      {
        "kind": "quote",
        "data": "“你爷爷连买葱都要赊两根。别把他写成生来就舍得死的人。”　沈兰舟"
      }
    ]
  },
  {
    "id": "C02",
    "unit": "人物",
    "page": 18,
    "title": "三个能和你下地的人",
    "lead": "同伴　每处可突出一位同伴，换人不会封死主线",
    "body": [
      {
        "kind": "sub",
        "data": "P04　乔苇，二十五岁，掌舵人"
      },
      {
        "kind": "para",
        "data": "当年排在沈砚前面，第十一个应到。她认出自己的鞋印在新泥上走了两遍，才承认最近不敢沾水。她想要回掌船资格，最怕别人拿“受过役”替她决定余生。她能提前指出哪条水线会回涨。若她受牵制，玩家能用她留的白桨断开铜板。"
      },
      {
        "kind": "para",
        "data": "她叫沈砚“沈师傅”，两人吵过架才重新叫小满。即使她信任沈砚，也从未同意在公秤棚重演当年。"
      },
      {
        "kind": "sub",
        "data": "P05　温绫，二十八岁，照相师"
      },
      {
        "kind": "para",
        "data": "她的父亲替赔付会裁过那张割缆照。她以为父亲收了钱，直到看到旧底片边缘有两只扶住相机的手，才知父亲当时也被人挟持。她想保住照相馆，又知道公示原片会让所有旧客户生疑。她能固定一次镜室光位，独行则用台架。"
      },
      {
        "kind": "sub",
        "data": "P06　桑照，三十二岁，药谷送药人"
      },
      {
        "kind": "para",
        "data": "他背一口装着二十抽屉的小木箱，只有十九只装药。空的一只替离乡的病人带家书。他相信人有权烧掉自己的旧声，愿意翻译虞辛留下的洗砂记。玩家若私放过别人的遗言，他仍会救人，却不再替你说情。"
      },
      {
        "kind": "quote",
        "data": "乔苇问：“有一天我又把船开回那道门，你拿什么拦我？”　沈砚答：“把你那根桨给我。”　“这就对了。别来抢我手里的舵。”"
      }
    ]
  },
  {
    "id": "C03",
    "unit": "人物",
    "page": 19,
    "title": "归舟号的父女与买家",
    "lead": "冲突人物　理解动机不等于替他们免去后果",
    "body": [
      {
        "kind": "sub",
        "data": "P07　陆衡，五十二岁，归舟号东家"
      },
      {
        "kind": "para",
        "data": "他曾签过两张怕人看见的纸。第一张准许超额拖驳，第二张认定陆荷擅自毁货。现在他把刻有女儿名字的船板装在卧室窗外，天一亮，影子就落在他枕头上。"
      },
      {
        "kind": "para",
        "data": "他要在赔付榜入祠那天，让十二个人当众做一遍过门动作，配上女儿割缆的影像。镇上人信自己的眼睛，没几个人肯信被他买过的账房。他愿赔钱、愿坐牢，却一直没问过那十二个人愿不愿意。"
      },
      {
        "kind": "sub",
        "data": "P08　陆荷，遇难时二十四岁，领船工"
      },
      {
        "kind": "para",
        "data": "她总能记住乘客穿的鞋，喜欢拿点名开玩笑。公学每次上船唱完名，她也拖着长音应一句“到”，惹一船人笑。她只有一把下钩用的短刀，刀柄刻着“来回”。从第一墓就能见到她补过的红篓把。"
      },
      {
        "kind": "para",
        "data": "事故里她确实割了缆。最后一声答到留在旁边记工的宽簧上。她没有拿过鱼牌，也没有被记成第十三名役工。"
      },
      {
        "kind": "sub",
        "data": "P09　杜秉文，三十九岁，河务局稽核"
      },
      {
        "kind": "para",
        "data": "他的理想是有一批绝不会在洪水前逃跑的工人。他替陆衡打通运输，条件是事后交出空白名筒。把他从台上扳倒要靠调运单、试工文书和一位愿意作证的役工。就算证据不足，玩家仍可让他拿不到能用的设备。"
      },
      {
        "kind": "note",
        "data": "陆衡想重放一次过去，杜秉文看中往后每一次。两人在北峡分道，不能写成早已串好全部计划的师徒。"
      }
    ]
  },
  {
    "id": "C04",
    "unit": "人物",
    "page": 20,
    "title": "活着回来的人都有姓名",
    "lead": "新历十七年公学夜班册　按当年的应答顺序排列",
    "body": [
      {
        "kind": "table",
        "data": [
          [
            "号次与姓名",
            "如今在哪里",
            "可被玩家看见的一件事"
          ],
          [
            "01　贺满仓",
            "榆钱渡剃头铺",
            "第一拍把热毛巾叠成四角。先拉他，晚饭后他来帮你补名册。"
          ],
          [
            "02　赵禾",
            "公学代课",
            "把学生挪到木楼上。她保着十二人的原始签到纸。"
          ],
          [
            "03　韩春",
            "米厂过秤",
            "记得砖驳超了几格吃水。怕丢活，只肯指给你看。"
          ],
          [
            "04　田双",
            "下街裁缝",
            "缝过篓把上的红布。她想把它交还陆家。"
          ],
          [
            "05　胡小乙",
            "夜渡挑夫",
            "听见拍子就抓空绳。他愿意演示一次，但只肯在干地上。"
          ],
          [
            "06　罗伊",
            "纸扎铺",
            "给两位失踪者各扎一条船。她不同意把自己画进公示图。"
          ],
          [
            "07　林厚",
            "归舟号机工",
            "认得调运单上的私章，可同意出面指认杜秉文。"
          ],
          [
            "08　冯玉",
            "晒场记工",
            "她在安置所把汤碗按旧座次排好，缺席的人也有碗。"
          ],
          [
            "09　许川",
            "电报房",
            "截下过送错地址的试放电报。可证第二条线路仍通。"
          ],
          [
            "10　魏小棠",
            "乡约所抄工",
            "抄过慰问册，能指出旧卷里被粘住的折页。"
          ],
          [
            "11　乔苇",
            "榆钱渡",
            "过门前回头向沈砚伸出右手。重演时仍会做这个动作。"
          ],
          [
            "12　沈砚",
            "听瓦斋",
            "最后一声少年应答。答完又说了一句“还差一个”。"
          ]
        ]
      },
      {
        "kind": "note",
        "data": "十二人均在白芦生活。公学用碗、凳和手写纸条交代近况，无需十二位全程随行。陆荷与沈鹤年都在名册之外。"
      }
    ]
  },
  {
    "id": "C05",
    "unit": "人物",
    "page": 21,
    "title": "谁想要你带回来的东西",
    "lead": "势力与交易　每一方都有做得到和做不到的事",
    "body": [
      {
        "kind": "sub",
        "data": "F01　归舟号"
      },
      {
        "kind": "para",
        "data": "二十七户人靠它吃饭。陆衡给得出船、绞盘和工钱，叫不动药谷人替他洗掉私藏的声段。普通船工有的愿意翻案，有的只怕船行再吃一次官司。船工倒戈时先解缆撤船，少有人肯为东家卖命。"
      },
      {
        "kind": "sub",
        "data": "F02　河务局北段"
      },
      {
        "kind": "para",
        "data": "杜秉文借汛前巡检之名给名筒盖过公章。局里也有真正在修水道的人。若玩家交出私调证明，工程师会拆掉私接线，保留能用的泄水车。避开整座官署全员变脸的处理。"
      },
      {
        "kind": "sub",
        "data": "F03　药谷守簿人"
      },
      {
        "kind": "para",
        "data": "守簿人替乡里留存逝者准许留下的几句家话。族内有人主张全烧，有人靠替人听遗言糊口。桑照只担保玩家可以进谷，想借洗砂台，须先解决病屋夜间响起的错误召唤。"
      },
      {
        "kind": "sub",
        "data": "F04　落灯社"
      },
      {
        "kind": "para",
        "data": "靠收购墓货、转卖消息过活，分成看谁带货出来。领头的石七最怕有主之物砸手里。他能提前卖给你一张假路线，也能在你拿出原契后替你找出造假的人。欠他的账以修器劳务偿还，不会扣走剧情道具。"
      },
      {
        "kind": "sub",
        "data": "F05　白芦乡约所"
      },
      {
        "kind": "para",
        "data": "谁家得赔、谁能进祠、谁能留席，都绕不过这张桌子。乡约所能改正公开的旧榜，不能替个人同意公开遗言。先在客栈传遍故事再拿证据来，镇民会记住自己先听到的那个版本。"
      },
      {
        "kind": "note",
        "data": "真正会长期争夺的只有三样东西。归舟号要原场，河务局要可复用的名筒，受役的人要决定自己的声音能去哪里。"
      }
    ]
  },
  {
    "id": "D00",
    "unit": "六墓",
    "page": 22,
    "title": "一张可以走回头的路线图",
    "lead": "全卷路线　墓名沿用当地俗称，制作表按 T01 至 T06 排列",
    "body": [
      {
        "kind": "diagram",
        "data": "route"
      },
      {
        "kind": "sub",
        "data": "两条路都能先走"
      },
      {
        "kind": "para",
        "data": "沉灯浦工牌的正面压着乌牙关的铸号，背面浸着南岸药谷的蓝封蜡。先去机关古城，能用卸力架抬蛇巢下的药盘。先去万蛇墓，能用洗砂片使古城一排误响铜铃安静。没有这两件便利时，各有本地办法。"
      },
      {
        "kind": "sub",
        "data": "为什么一定要回家"
      },
      {
        "kind": "para",
        "data": "镜山回面台的入口藏在一张旧合影的负片里。在古城得到正确的框距，再从药谷带回显纹纸，照相馆才有条件复原底片。玩家在这一段必经回店，听见母亲说出当年替自己掖掉的那一句证词。"
      },
      {
        "kind": "sub",
        "data": "哪一种东西带得走"
      },
      {
        "kind": "para",
        "data": "主线收获优先存成笔录、托管实物或永久学会的工艺。每墓另有一件可陈列的代表性旧物和一段可选人情。失去收藏品会改变铺面与结算，不能让已确认的事实消失。"
      },
      {
        "kind": "note",
        "data": "每座墓的主路走通一次。北峡后必返沉灯浦内廊，不重打首领。终局前可补录，终局后看余波。"
      }
    ]
  },
  {
    "id": "D01",
    "unit": "六墓",
    "page": 23,
    "title": "T01　水下皇陵",
    "lead": "沉灯浦的陶后陵　水线、气室与第一场点名",
    "body": [
      {
        "kind": "quote",
        "data": "水退了半尺，墙上那排刻着孩子身高的线，忽然全都到了我的头顶。"
      },
      {
        "kind": "sub",
        "data": "墓主与入口"
      },
      {
        "kind": "para",
        "data": "当地人说皇后陶照把水装进了棺材，免得来世再受旱。真实的后陵建在测试闸旁，墓道与检修廊共用外门。三百多年前河道摆动淹没下层，祭祀才移到岸上。枯水露出的石兽嘴里含着归舟号刚换的白麻绳。"
      },
      {
        "kind": "sub",
        "data": "行进顺序"
      },
      {
        "kind": "para",
        "data": "从拴马石下到倒置的渡亭，听气眼的断续吐泡，寻找可换气的高龛。放低前池能走进名廊，却会灌满后池。第一次操作只淹一面墙上的灯，让人先看清代价。中段要借后池浮起的棺台，才能够到上层止回板。"
      },
      {
        "kind": "sub",
        "data": "小首领　撑篙翁"
      },
      {
        "kind": "para",
        "data": "一具卡在环轨上的渡偶。先顶篙，再横扫，最后停下把篙从砖缝里拔出来。引它顶穿结盐的排水栅，可以省一次潜水。硬拆也能过，之后改用气龛旁的手轮放水。"
      },
      {
        "kind": "sub",
        "data": "守墓者　十二灯母"
      },
      {
        "kind": "para",
        "data": "十二座女侍灯共用一台浮筒，水位抬高时逐排甩出压船的链索。玩家先认出唯一没有倒影的空灯座，借机换池，让浮筒落在支架上。最后由玩家手动插闩截停，或趁链索绷紧切开外侧传动。"
      },
      {
        "kind": "note",
        "data": "水下看灯焰被玻璃罩压扁，水面看同一盏灯拉成长线。危险先给波纹和链影，再给闷响。关掉声音也能读懂。"
      }
    ]
  },
  {
    "id": "D11",
    "unit": "六墓",
    "page": 24,
    "title": "沉灯浦留下的两笔欠账",
    "lead": "第一墓出土与回访　谁在钟里，谁进了内廊",
    "body": [
      {
        "kind": "sub",
        "data": "主证 K01　双槽点名轴"
      },
      {
        "kind": "para",
        "data": "把自己的铜鱼贴上第一槽，少年声答“到”。换成空鱼，第一槽安静，第二槽仍答“到”。这就证实当年的声音在鱼腹和轴上各存一份。十二格答声都在，最末一格旁边多了一道宽簧擦痕。原轴暂留湿壁内，玩家只取下直通打捞船的试音簧。"
      },
      {
        "kind": "sub",
        "data": "可查 E01　两道水尺"
      },
      {
        "kind": "para",
        "data": "浮台下卡着船工每日描吃水的两根旧尺。事故当日，渡船只压到黄线，平驳却过了红线。按真实吃水重新拓印，韩春愿在背面按手印。拿到新尺后若没下水，可从气龛上面的检修窗反拓同一组数字。"
      },
      {
        "kind": "sub",
        "data": "旧物 O01　缺尾银鳊"
      },
      {
        "kind": "para",
        "data": "后陵祭台有一枚尾尖朝里的银鱼，腹下刻“二闸工家用”。擦亮出售、保留原痕或交给乡约所各有一段回信。留下原痕，能在后续展柜里看见一双小手长期捏它留下的磨损。"
      },
      {
        "kind": "sub",
        "data": "回店与再下水"
      },
      {
        "kind": "para",
        "data": "沈兰舟给你看寄存了七年的木箱。母亲把灯往箱底一照，露出祖父画的一只缺口圈。旁边写着“陆家，一趟”。账页上同时显出古城铸号和药谷封蜡。公学临时收留十二人中暂时不能回家的几位。"
      },
      {
        "kind": "para",
        "data": "点名轴下方仍有两块刻着人名的检修板，厚石门被缆轮压死，外侧开不到。到北峡卸掉配重才可折返。回访时点名声已停，气室里只听得见芦根滴水。"
      },
      {
        "kind": "note",
        "data": "章末保留疑问。是谁把一口古钟接到新绳上？沈鹤年若已脱险，为什么木箱在外，人却不见了？"
      }
    ]
  },
  {
    "id": "D02",
    "unit": "六墓",
    "page": 25,
    "title": "T02　机关古城",
    "lead": "乌牙关的铸工城　移动街区、配重与停机顺序",
    "body": [
      {
        "kind": "quote",
        "data": "有人在屋檐底下画了一排小脚印。等整条街向右挪开，我才知道那是让孩子躲车用的。"
      },
      {
        "kind": "sub",
        "data": "一座有门牌的坟"
      },
      {
        "kind": "para",
        "data": "铸工们在山腹造了一座试装城，家属住在上层木街。封停那年，塌毁的下层被填成合葬坑。城门至今挂着“今日轮休”的木牌。岑九的空棺摆在议工堂，里面全是别人寄存的门牌。"
      },
      {
        "kind": "sub",
        "data": "行进顺序"
      },
      {
        "kind": "para",
        "data": "进城先看三户门前挂的东西。药铺的铜铃通风井，染坊的红绳通升降房，面铺的白粉能显出刚挪动过的地缝。转动中轴只换内街，外围墙上的箭头永远可信。错转可以就地退一格，不能把玩家关在两座建筑中间。"
      },
      {
        "kind": "sub",
        "data": "小首领　双钳巡尺"
      },
      {
        "kind": "para",
        "data": "它沿两条垂直的尺轨夹取超出线外的物件。第一钳锁住方向，第二钳才收口。扔一块废门牌吸走一钳，或站到白粉边缘诱它夹住升降房的吊绳，街面就会偏向密室。"
      },
      {
        "kind": "sub",
        "data": "守墓者　负城将"
      },
      {
        "kind": "para",
        "data": "背着半栋钟楼的施工巨偶。它先落腿固定地面，再举楼换街。打断腿闩能使它沿地沉降，代价是窄巷被楼身压住。选择把对重依次送上两肩，它会平稳跪下，留出穿堂旧路。两条路线都能进议工堂。"
      },
      {
        "kind": "note",
        "data": "以榫头退半寸、积尘掉落和铃锤先抬起预告整街移位。巨偶的攻击改变道路，下一回合玩家要重新找落脚点。"
      }
    ]
  },
  {
    "id": "D12",
    "unit": "六墓",
    "page": 26,
    "title": "工匠给后人留了一步退路",
    "lead": "第二墓出土与回访　命令究竟先到哪一只手",
    "body": [
      {
        "kind": "sub",
        "data": "主证 K02　退拍尺"
      },
      {
        "kind": "para",
        "data": "岑九在尺背留下两个相距七指的孔。先钉住动作轮，再让声轮往前走一格，号子就能在无人服役时放完。玩家亲手让一排没有接上役偶的铜嘴唱完工歌，学会“退拍”。两孔的距离也是固定副筒的框距。"
      },
      {
        "kind": "sub",
        "data": "可查 E02　缺角调运联"
      },
      {
        "kind": "para",
        "data": "近七年的新铜比旧轨亮一圈。收货联右角缺了一牙，编号“北运四七”。仅凭这个号只能追到归舟号和河务局共用的货栈。将它同旧泵房的货单残角拼上，才看得见实际经手人的签押。错过后可回议工堂从账台侧板拓底联。"
      },
      {
        "kind": "sub",
        "data": "旧物 O02　九户门牌匣"
      },
      {
        "kind": "para",
        "data": "九枚门牌中有一枚背面刻着房东逐年减租的数目。保留排列能帮面铺后人找到城里那间代人收养孩子的灶房。打乱出售，买家会把它们配成一套虚构的将军府门禁。"
      },
      {
        "kind": "sub",
        "data": "回店与路线差异"
      },
      {
        "kind": "para",
        "data": "先来古城，获得卸力架，能在药谷救出被压在药盘下的一窝幼蛇。后到古城，可用药谷洗砂片把巡尺诱铃静掉一组。两条路都能查出机关允许人把声音与动作分开。"
      },
      {
        "kind": "para",
        "data": "若负城将跪下，回访走钟楼下的旧街，面铺后人已经扫去了灶灰。若楼身压街，矿工会搭一条屋脊栈道，门牌匣仍可从天窗找。已拿过的唯一物品只留空槽。"
      },
      {
        "kind": "note",
        "data": "议工堂的碑上只写“未到者记欠”。初读像扣工钱。到帝陵才能知道，死人留下的工位也必须由活人来补。"
      }
    ]
  },
  {
    "id": "D03",
    "unit": "六墓",
    "page": 27,
    "title": "T03　万蛇墓",
    "lead": "南岸药谷的医官葬洞　热源、气流与归还遗声",
    "body": [
      {
        "kind": "quote",
        "data": "每一只药瓶上都写了两个人的姓名。一个是病人，一个是获准听他最后一句话的人。"
      },
      {
        "kind": "sub",
        "data": "病屋与葬洞"
      },
      {
        "kind": "para",
        "data": "虞辛把旧病屋改成长期观察役工的地方。洞内地热常年不退，蛇顺着暖铜管进来过冬。后来医官和愿意留下的病人葬在上层干洞，守簿人每年迁一次薄筒。近来的夜响来自一只被盗换过的总阀。"
      },
      {
        "kind": "sub",
        "data": "行进顺序"
      },
      {
        "kind": "para",
        "data": "看蜡滴朝向辨热源，看吊穗辨风向。先把暖盘移开药柜，蛇群跟着热处走。误把两间屋的热气全抽走，低温会令旧胶开裂，药柜倒塌，玩家改从床下风道绕行。受瘴先退到有白穗的休息处，使用谷中清露散。"
      },
      {
        "kind": "sub",
        "data": "小首领　挂壁婆"
      },
      {
        "kind": "para",
        "data": "一条腹侧有旧伤的攀岩大蛇。它只袭击跨过巢线的人。顺墙挪开热罐就可引它转身，或趁前扑落地解开缠尾的旧网。救它之后，追兵无法从这条墙廊悄悄跟上。"
      },
      {
        "kind": "sub",
        "data": "守墓者　千鳞母"
      },
      {
        "kind": "para",
        "data": "老蛇盘在恒温水槽上，两侧成百小蛇在换气时同时扬头。玩家先分出两条暖路，再让母蛇看到巢里的幼蛇，整窝便会迁往温洞。若选择迎战，要辨认扬头虚晃、压腹横扫和咬空后的盘身间隙。杀死它能清出近路，幼蛇会散进药田。"
      },
      {
        "kind": "note",
        "data": "蛇有体温偏好和护巢范围。镜头先给蜡泪和鳞片方向，不能从一块空地上突然刷出蛇王。"
      }
    ]
  },
  {
    "id": "D13",
    "unit": "六墓",
    "page": 28,
    "title": "有些遗言应该留在瓶里",
    "lead": "第三墓出土与回访　如何只抹去服役的那一格",
    "body": [
      {
        "kind": "sub",
        "data": "主证 K03　虞辛洗砂簿"
      },
      {
        "kind": "para",
        "data": "手书把名筒分成三层。外圈给人听，中圈标出发令顺序，内圈记谁要照做。用两只废筒做实验，先移开外圈，再单洗内圈。仍然能听见一声咳嗽，配在旁边的假手却垂下来。沈砚学会分层清役，拿到照相馆所需的显纹纸。"
      },
      {
        "kind": "sub",
        "data": "可查 E03　借工试书"
      },
      {
        "kind": "para",
        "data": "有人以河工伤病问卷为名，收集一批没有填工期的应名书。桑照认得落款处一笔错字，能追回杜秉文要的第一批空筒。取走试书时不用打开任何一名病人的遗声瓶。漏拿可从守簿人交还的旧封套找回抄件。"
      },
      {
        "kind": "sub",
        "data": "旧物 O03　两姓药铃"
      },
      {
        "kind": "para",
        "data": "铃身铸着医官和病人的姓。失主家人只愿公开一声铃，不愿旁人听里面的谈话。照做，下一次回谷会有人捎来一封口述病史。若擅自播放，得到一条指向暗门的捷径，但暂时失去桑照对公开展览的担保。"
      },
      {
        "kind": "sub",
        "data": "归还一件旧债"
      },
      {
        "kind": "para",
        "data": "能交还已听过的原瓶、撤下展签、当面说明播放过的范围。桑照会在登记簿留下“曾误开”的铅注，再愿意帮忙。修复关系不会把旧事从日志里擦干净。它也不会替家属补签同意。"
      },
      {
        "kind": "note",
        "data": "回访时，迁巢路线的谷口多出晾药席。猎杀路线的药田挂起防蛇铃，送药人得绕路。两种结果都保留回收主证与试书的通道。"
      }
    ]
  },
  {
    "id": "D04",
    "unit": "六墓",
    "page": 29,
    "title": "T04　镜中迷宫",
    "lead": "镜山回面台　照片边缘、左右反转与被删掉的四息",
    "body": [
      {
        "kind": "quote",
        "data": "镜里的我伸手把灯吹灭了。我往后挪了一步，才看清那个人的袖口比我短了三寸。"
      },
      {
        "kind": "sub",
        "data": "先在铺里见一次鬼"
      },
      {
        "kind": "para",
        "data": "按七指框距将显纹纸压在公学旧合影的玻璃底片上，屋脊旁多出一列回面台的送筒人。照片没变，原先相框压住的边缘显了出来。母亲取出当年问话的抄件。沈砚说的是“是她割的，割完门才又开了”。最后七个字被划去。"
      },
      {
        "kind": "sub",
        "data": "行进顺序"
      },
      {
        "kind": "para",
        "data": "沿照片里反写的山门匾额找到影库。闻白的衣冠匣在最里层，每一代保管人都往台背贴一张自己的背影。亮镜留旧动作，熏黑处只照当下。移动灯罩，让同一只手先后穿过两种表面，便能确定面前的人是否还在现场。"
      },
      {
        "kind": "sub",
        "data": "小首领　描眉客"
      },
      {
        "kind": "para",
        "data": "落灯社的活人，戴着半张薄铜面具，一直贴着旧巡工的残影前进。滴水会穿过影子，却会顺他的肩膀偏折。揭穿后可以追、谈或放他离开。若放人，他会在北峡退你一盏真灯。"
      },
      {
        "kind": "sub",
        "data": "守墓者　合面官"
      },
      {
        "kind": "para",
        "data": "六扇镜背共用一套剪臂。照影在正面举刀，剪臂从另一扇镜的后侧伸出。按框号确认真轴，转窄光束让三面影子同时露出缺口，再锁臂。也可砸掉侧镜强过，此后只能从底稿复原一段旁证。"
      },
      {
        "kind": "note",
        "data": "角色真身有脚底阴影和水痕。假影永远沿原帧走，不能突然学会追着玩家跑。低画质保留袖长、落滴和框号。"
      }
    ]
  },
  {
    "id": "D14",
    "unit": "六墓",
    "page": 30,
    "title": "同一幅画，裁两刀就能换凶手",
    "lead": "第四墓出土与回访　分开近年的剪接与七年前的裁图",
    "body": [
      {
        "kind": "sub",
        "data": "主证 K04　归舟号试放单与废轨"
      },
      {
        "kind": "para",
        "data": "七年前，河务局让照相馆裁去割缆照右侧的门轮。七年后，陆衡借用回面台，试放从沉灯浦检修窗取出的便携副筒。为免第一轮就传出女儿的“我割的”，他在试音鼓上跳过四息，连着后面的救人喊话也被裁没了。签收人一栏是陆衡本人的笔迹。"
      },
      {
        "kind": "para",
        "data": "副筒只录到门前，缆轮背后还留着盲区。沈砚学会辨认接缝，把声段按现场同一声铁碰铁对齐。缺失的内容仍须找到真实的另一条记录。"
      },
      {
        "kind": "sub",
        "data": "可查 E04　宽边玻璃片"
      },
      {
        "kind": "para",
        "data": "温绫把未裁照片放回原框。右侧有一只被绳卡住的回转轮，左侧有人攥着她父亲的手。认得轮型的人能证明割缆与开门同时发生。若侧镜已毁，照相馆保存的接触印样也能证明这一点，展柜只能放纸相。"
      },
      {
        "kind": "sub",
        "data": "旧物 O04　背脸镜"
      },
      {
        "kind": "para",
        "data": "匣盖内有闻白六月离京时的手记。那时官府还没宣布皇帝驾崩。他记着自己最后一次进宫那天听到的“奉先帝口谕”五个字。这是第一处指向旧朝错日的线索，没收藏镜子也能从君令副本读到。"
      },
      {
        "kind": "sub",
        "data": "镜山以后"
      },
      {
        "kind": "para",
        "data": "陆衡承认试放，邀请你到绝梁祠帮他补齐女儿的声段。温绫会按玩家选择在店门口挂出整幅照片，或关起门让当事人先看。两种选择都能去北峡，沿途乡民对你的称呼却会变。"
      },
      {
        "kind": "note",
        "data": "此时能断定谁接了新钟，仍不能说已经看清陆荷割缆的完整原因，更不能提前播放她最后的回答。"
      }
    ]
  },
  {
    "id": "D05",
    "unit": "六墓",
    "page": 31,
    "title": "T05　悬空神殿",
    "lead": "双阙峡绝梁祠　风载、索桥与一个人留下的重量",
    "body": [
      {
        "kind": "quote",
        "data": "一百多双旧鞋供在梁上，鞋尖都朝山外。守祠人说，活人经过这里，总得留下一点重量。"
      },
      {
        "kind": "sub",
        "data": "祠里供的是什么"
      },
      {
        "kind": "para",
        "data": "古人每次修桥前会把一双装砂的鞋挂上梁，按实际过桥人数校载。久而久之，家属把亡者旧鞋也挂上去。温迟割断传动前把自己的鞋放到外侧，告知后来者有一处假配重。梁下那间白木小屋便是他的墓。"
      },
      {
        "kind": "sub",
        "data": "行进顺序"
      },
      {
        "kind": "para",
        "data": "从风旗和倒悬铜坠判断两侧哪边在承压。把行李挂上外索，轻装通过内桥。中途必须在前进与回收旧物之间重新分配配重。单人用载砂鞋，同伴路线能分两边同时移动。旧物托管在桥头，跌落后可以取回。"
      },
      {
        "kind": "sub",
        "data": "小首领　挂索校尉"
      },
      {
        "kind": "para",
        "data": "一具倒挂的修桥偶，只沿受力最大的索移动。松一边、紧一边，诱它剪开封住旧梯的烂绳。想保留绳上结记，可等阵风将它推到外梁，用摆锤使它锁进检修架。"
      },
      {
        "kind": "sub",
        "data": "守墓者　百履神"
      },
      {
        "kind": "para",
        "data": "数十双配重靴依次落在桥板上，远看像一群人从崖下走来。前三排按轻重走，最后一排跟风转向。取下那双从不晃动的假鞋，将两端压平，露出鼓轴。手动把止动盘送进槽里，桥才会落到帝陵的门槛上。"
      },
      {
        "kind": "note",
        "data": "峡中禁用突然断桥的无提示死亡。第一块松板只掉砂，第二次才倾斜，最后给出抓边和回拉窗口。"
      }
    ]
  },
  {
    "id": "D15",
    "unit": "六墓",
    "page": 32,
    "title": "山顶的工票，河底的两个人",
    "lead": "第五墓出土与回访　决定性的证据分处两地",
    "body": [
      {
        "kind": "sub",
        "data": "主证 K05　双工台拓图与两条旧缆"
      },
      {
        "kind": "para",
        "data": "绝梁祠管的是就地力鼓及分段水闸。图上标明，北峡停轮后下游检修龛可以从外门手动泄压。祠里没有七年前的完整录声。陆衡出示他带上山的副筒，残影只够辨认女儿握刀。杜秉文趁停轮带走主鼓启动柄，借公用检修梯抢先进了帝陵。"
      },
      {
        "kind": "sub",
        "data": "必经回程　把两个人找回来"
      },
      {
        "kind": "para",
        "data": "由祠外货梯返航，沈砚在沉灯浦放掉内廊余压，靠乔苇抛来的红篓脱险。先见到缆轮下陆荷的刻字短刀，再见到检修龛里的半截木尺，与家中断口吻合。乡约所依据两处位置、随身物和原班家属辨认，分别登记两人遇难。空心递筒里卡着祖父的最后工票。"
      },
      {
        "kind": "para",
        "data": "带回的三轨母筒扭坏了共轴。只有帝陵里尚存一张能同步支住三筒的听案桌。回到北峡用已通的货梯，不重打首领。杜秉文独自拿着柄，没有母筒，暂时无法向白芦发令。"
      },
      {
        "kind": "sub",
        "data": "可查 E05　陆衡的初签"
      },
      {
        "kind": "para",
        "data": "用祠里扣下的运费册向陆衡对质，他交出同意拖驳的底单。若他闭口，可到归舟号取旧账房封存的副联。证据影响他后来怎样担责，不决定沈砚能否进帝陵。"
      },
      {
        "kind": "sub",
        "data": "旧物 O05　定风鞋"
      },
      {
        "kind": "para",
        "data": "温迟留下的配重鞋里有他女儿的第一颗乳牙。玩家保留鞋内原砂，祠下的守桥人会把挂反的那一双重新摆正。"
      },
      {
        "kind": "note",
        "data": "回店时母亲先问“他们离得远不远”。无论先念哪份名单，她都把留了七年的两副碗筷并在一起收起。"
      }
    ]
  },
  {
    "id": "D06",
    "unit": "六墓",
    "page": 33,
    "title": "T06　长生帝陵",
    "lead": "绝梁祠下的先帝行台　还原命令，决定谁能使用它",
    "body": [
      {
        "kind": "quote",
        "data": "石门后面没人守灵。十二个空凳子朝着一张公案，案上那碗黑砂还在慢慢地转。"
      },
      {
        "kind": "sub",
        "data": "帝陵的三层"
      },
      {
        "kind": "para",
        "data": "外殿是替工人补名的班房，中层是装着双份遗诏的听案堂，最深处才是容璟的棺室。尸身只剩白骨，铜制礼冠却被反复取用，内圈磨得比外面更亮。裴奉曾让披甲的传令偶戴着它，替皇帝巡过下城。"
      },
      {
        "kind": "sub",
        "data": "小首领　补名吏"
      },
      {
        "kind": "para",
        "data": "它朝空凳盖印，每补入一格，就有一尊当值铜偶站起来。拆开工牌与印床，能让下一枚印落在废纸上。也可利用铜偶照旧例护送名簿的习惯，把它们集体引进侧厅。抢回启动柄后，杜秉文企图把一只空筒藏进衣内。"
      },
      {
        "kind": "sub",
        "data": "守墓者　千秋君"
      },
      {
        "kind": "para",
        "data": "第一段，冠偶挥袖发号。玩家看地上板缝认出真正撞向自己的两座值役偶。第二段，十二工位同时升起，重锤分批落下。借退拍尺让重锤的动作落后号令一格，改走刚刚砸过的区域。"
      },
      {
        "kind": "para",
        "data": "最后，玩家把母筒外圈接上声轮。祖父的声音喊“跟我走”。若照做，会回到补名位。玩家可把引路灯移到空凳，让冠偶执行迎驾，或直接锁住礼冠下的传动销。冠偶跪下，听案桌露出第三条槽。"
      },
      {
        "kind": "note",
        "data": "这里的胜负取决于能否分清人、命令和动力。终局选择另行确认，最后一次攻击不能替玩家选结局。"
      }
    ]
  },
  {
    "id": "D16",
    "unit": "六墓",
    "page": 34,
    "title": "第十三声",
    "lead": "最后重演　下列对白应逐句出现，保留停顿",
    "body": [
      {
        "kind": "sub",
        "data": "主证 K06　同一声铁响"
      },
      {
        "kind": "para",
        "data": "工台轨只能看见十二个孩子，缆轮轨只见一只拿刀的手，记工宽簧收下了门外说的话。玩家按铁臂撞石的一声，把三段时间对齐。先看到缆线咬住门轮，再看到陆荷割缆。绳头弹走，门轮重新转动，乔苇的手才够到沈砚。"
      },
      {
        "kind": "quote",
        "data": "沈鹤年喊：“沈砚！”　少年的声音答：“到！”他迟迟不动，“还差一个。”"
      },
      {
        "kind": "quote",
        "data": "祖父转向门外，像在渡口陪孩子玩过许多次那样，郑重喊了一声：“陆荷！”"
      },
      {
        "kind": "quote",
        "data": "河风把她的尾音吹得老长。“到——小满，先替我占个位。”"
      },
      {
        "kind": "sub",
        "data": "随后让玩家自己问"
      },
      {
        "kind": "para",
        "data": "从铺里带来的修理簿摊在桌上。玩家可问今年门口换了什么树，或今天母亲穿了什么颜色。不论选哪句，老人的声音都从同一处裂纹开始，“跟我走”。抬起听针，改读他写在工票上的最后一行。"
      },
      {
        "kind": "quote",
        "data": "“兰舟，鱼是我发的。人救上来，工没退。记得给孩子们退工。还欠陆家一趟，算我账上。”"
      },
      {
        "kind": "sub",
        "data": "可查 E06　三日拓"
      },
      {
        "kind": "para",
        "data": "御医封棺牍记五月初六，雨闸令记初八，发丧榜记八月十六。拓全三处，便能单独展出旧朝案。"
      },
      {
        "kind": "sub",
        "data": "旧物 O06　无字玉玺"
      },
      {
        "kind": "para",
        "data": "另有一枚无字玉玺，底下的字都在可换的铜板上。拿去估价，石七第一回当着你说，这件东西他不敢收。"
      },
      {
        "kind": "note",
        "data": "听见陆荷应到即完成第十三声的回收。选择公开时可只公开门轮、断缆和过门的顺序。最后的玩笑属于在场的人。"
      }
    ]
  },
  {
    "id": "E01",
    "unit": "回镇",
    "page": 35,
    "title": "听瓦斋怎么养活这一家人",
    "lead": "铺面循环　修旧、辨伪、寄售、交存与私藏",
    "body": [
      {
        "kind": "sub",
        "data": "开门先看桌上积了几件活"
      },
      {
        "kind": "para",
        "data": "前柜处理街坊送来的委托，后桌修复从墓里带回的旧物。常用货币是银角，米、船油和纸张常拿来抵工钱。下地能省买旧料的钱，铺里挣来的钱能让下一趟多带一盏备灯。钱花完了，母亲会给一份可做完的补瓷活，保留基础船位和必要照明。"
      },
      {
        "kind": "sub",
        "data": "一只旧碗的四种价格"
      },
      {
        "kind": "para",
        "data": "有人拿来一只缺了底款的青碗。只补裂口，工钱够付一次短渡。填上仿款转卖，赚得多，照相馆留了修前的样子。留下旧铆钉再对公学汤账，发现它是事故夜留碗之一。物件交回俞婆，她会讲清那晚是谁在碗底压了钱。"
      },
      {
        "kind": "sub",
        "data": "旧物不只一条出路"
      },
      {
        "kind": "para",
        "data": "普通旧货可以买进卖出、拆料、练手。六件代表旧物各只有一个去向，修复后仍能选择陈列、交存或经人转让，人物反应跟着实际去向走。无字玉玺石七拒收，仍可交馆或自留。有明确主人的物件须先处理认领。主证单设锁页，既不能当废料也不占背包。"
      },
      {
        "kind": "sub",
        "data": "玩家的铺子会留下什么"
      },
      {
        "kind": "para",
        "data": "寄售多，堂前一天三拨客人，有时来的是追问旧货的人。托管多，后桌的姓名签和封条渐渐压过估价牌。私藏多，夜里打烊后能独自点亮一排展柜。三种日子都能过，不用单一善恶数值替所有人表态。"
      },
      {
        "kind": "note",
        "data": "每次出门前留一件小事待办，回来就有地方落脚。第一次是母亲的账，最后一次是替谁留一把椅子。"
      }
    ]
  },
  {
    "id": "E02",
    "unit": "回镇",
    "page": 36,
    "title": "六件碰巧落到手上的事",
    "lead": "可选故事　每件都能在回镇后听到一句回应",
    "body": [
      {
        "kind": "sub",
        "data": "S01　谁付了第十四碗"
      },
      {
        "kind": "para",
        "data": "替俞婆补青碗，查公学汤账，找到碗底夹着的半枚船钱。陆衡当晚替女儿付过席钱，次日却坚持她下落不明。让他自己对俞婆解释，或把钱放回碗底。后来在祠里，他会主动开口，或先等别人叫他。"
      },
      {
        "kind": "sub",
        "data": "S02　面铺没人来认"
      },
      {
        "kind": "para",
        "data": "依门牌匣顺序走到旧灶房，看出九户孩子都在同一面墙上量身高。匣已转手，可用出手时留下的拓纸。替后人改掉“绝户”的展签，钟楼下会多一排孩子画的门。"
      },
      {
        "kind": "sub",
        "data": "S03　只许听一声"
      },
      {
        "kind": "para",
        "data": "一位母亲同意把药铃借给沈砚，只准响一声。旁边的药瓶却能说出密道方位。守约的人能从家书读到另一条路线，失约的人可主动说明并补救。终局展柜按家属实际允许的范围陈列。"
      },
      {
        "kind": "sub",
        "data": "S04　背影照"
      },
      {
        "kind": "para",
        "data": "找到温绫父亲最后一张自拍，照片里只照到肩膀。把底片左右两边各洗一次，可以拼出站在他身后那人的制服袖口。是否公开由父女商量，玩家能决定要不要做一张副本交给乡约所。"
      },
      {
        "kind": "sub",
        "data": "S05　鞋里半两砂"
      },
      {
        "kind": "para",
        "data": "守桥人坚持父亲的鞋轻了。拿配重簿对出半两误差，发现一只纸折的小船。把纸船送回孩子手里，北峡返程多一段不收费的渡船。也能按原样放回，保留她与父亲的一个秘密。"
      },
      {
        "kind": "sub",
        "data": "S06　下城第八百四十二户"
      },
      {
        "kind": "para",
        "data": "史官写了八百四十一户，碑背多了一位没有门牌的婆婆。查清她借住在女儿家。新碑可以按户刻，也可以加刻未另立户者的姓名。这个决定会改变片尾镜头停在哪一行。"
      }
    ]
  },
  {
    "id": "E03",
    "unit": "回镇",
    "page": 37,
    "title": "开场的第一晚可以怎样玩",
    "lead": "实机叙事样段　从听见答声到亲手决定下水",
    "body": [
      {
        "kind": "sub",
        "data": "一　外柜"
      },
      {
        "kind": "para",
        "data": "钟一响，母亲伸手扶住账架。镜头停在晃动的茶水上，映出窗外站得笔直的贺满仓。抽屉在画面下方响了一下，门闩被人从外面挤开。此时开放查看抽屉和冲到街上两个动作，先后顺序存入日志。"
      },
      {
        "kind": "sub",
        "data": "二　河阶"
      },
      {
        "kind": "para",
        "data": "若先冲出去，用竹凳横在第二级石阶上。贺满仓仍向前走，腿抵在凳上。他忽然对着玩家肩后笑，“沈师傅，你爷爷说我站错队了。”若先看鱼，乔苇已经拉住他，替他抖落布鞋里的小石子。第二种情况下去公学找赵禾补回名单。"
      },
      {
        "kind": "sub",
        "data": "三　修复桌"
      },
      {
        "kind": "para",
        "data": "不弹出长段说明。玩家把铜鱼放回湿布，听见半截“到”，再移到干布上，声音消失。试着翻面，发现腹鳞缝里夹着一小截不是自家铺子用的棉线。母亲这才开口，“当年你攥得太紧，指头是我一根一根掰开的。”"
      },
      {
        "kind": "sub",
        "data": "四　打烊"
      },
      {
        "kind": "para",
        "data": "守棚人把工具箱抬上门板。打开箱盖，里面一册《水作修理簿》，背面倒过来才读得出《盗墓笔录》。箱里的半幅水尺图上，祖父把明明能开的正门重重涂掉，另画了一条贴水走的小路。没有任务箭头，图上石兽嘴里露着白绳，和今日捞钟照上的一模一样。"
      },
      {
        "kind": "quote",
        "data": "最后一次出门前，母亲把一块干布塞进你袖里。“下去以后，看见他，先把手给他擦干。他怕冷。”"
      },
      {
        "kind": "note",
        "data": "存档落在整装之前。能重读纸图、补看照片，随时取消备船。关闭游戏后不消耗电池、食物或故事时间。"
      }
    ]
  },
  {
    "id": "E04",
    "unit": "回镇",
    "page": 38,
    "title": "三处可以读出不同意思的原文",
    "lead": "游戏内文本示例　字体与笔迹分层，后注不要覆盖原字",
    "body": [
      {
        "kind": "sub",
        "data": "沈鹤年的修理簿　第一页背面"
      },
      {
        "kind": "quote",
        "data": "昨从后门下去。正门石头没坏，门底下倒添了新东西。两只放灯的手，一只朝里，一只朝外。朝外那只磨得厉害。人走到里面，还是想出来的多。"
      },
      {
        "kind": "quote",
        "data": "量了水口，三尺六。借了陆家一趟船，船上那丫头偏说我把她的白绳画黑了。小满替她描了一道粉。"
      },
      {
        "kind": "para",
        "data": "早看只得到方向。重新照湿书页，白粉在墨线边上断开，指向能放下手轮的检修窝。知道结局后，这一页也是三个人曾经平安出过一次船的证据。"
      },
      {
        "kind": "sub",
        "data": "公学慰问册　夹页"
      },
      {
        "kind": "quote",
        "data": "棠记。饭十二碗。另二碗不收。陆东家搁钱一半。沈家掌柜叫我把她爹那只碗扣过来。她说老头子要回来自己洗。"
      },
      {
        "kind": "para",
        "data": "魏小棠写字喜欢省人名。若已经见过俞婆，她会告诉你，“不收”写的是不计席钱，并没有谁把饭退回来。"
      },
      {
        "kind": "sub",
        "data": "闻白留给接班人的话　镜背小字"
      },
      {
        "kind": "quote",
        "data": "初六记大行，初八闻圣谕。两事皆亲见，不敢删其一。后之人若以我为妄，可将发丧之日一并刻下。"
      },
      {
        "kind": "para",
        "data": "到过帝陵再读，笔录允许把三枚日签逐张压进凹槽。压错了，只出现矛盾的先后次序。不会因为玩家点错一次，就把新结论写入永久档案。"
      },
      {
        "kind": "note",
        "data": "史官惜字，工匠记尺寸，乡里人记谁欠谁。关键原文留下原貌，另附白话便签和可放大的局部图。"
      }
    ]
  },
  {
    "id": "H01",
    "unit": "终局",
    "page": 39,
    "title": "听案桌上最后三次落手",
    "lead": "结局规则　先解除控制，再决定保留什么、给谁看",
    "body": [
      {
        "kind": "sub",
        "data": "第一处　令柄"
      },
      {
        "kind": "para",
        "data": "制住千秋君，先强制停轮，取回杜秉文私藏的最后一只空筒。把 K06 三段母筒读全后自动落下“听案前”独立存档。此时允许回镇补旁证，不会重新跑冠偶战。沈砚用退拍尺分开两轮。声轮靠手摇就能回放，动作轮必须由玩家主动重新接上。"
      },
      {
        "kind": "sub",
        "data": "第二处　如何处置役印"
      },
      {
        "kind": "para",
        "data": "可毁掉总鼓，或用退拍尺、洗砂簿分离并清洗十二格役印。两条都能让十二个人恢复自由。若明知有人拒绝还要把动作轮接回去，必须先回镇，在公秤棚安排一次当众重演。界面明确说明会把在场旧役卷入，再确认一次。"
      },
      {
        "kind": "sub",
        "data": "第三处　谁能看"
      },
      {
        "kind": "para",
        "data": "清役以后，可以将原声封存归户，或做一场仅展示机械动作与文字证据的公开听案。后者需要两道水尺、宽边照片、初签底单，缺什么会列出可回访地点。杜秉文的处分、公示方式、药谷关系和展柜归属分别计算，不改变七年前的实情。"
      },
      {
        "kind": "table",
        "data": [
          [
            "处理方式",
            "结局",
            "会留下的东西"
          ],
          [
            "毁掉总鼓",
            "G01　河上无声",
            "总鼓和已装入的母筒一并损毁，拓本与零散旧声还在。"
          ],
          [
            "清役后私下归还",
            "G02　给你留座",
            "每人拿回个人声段，旧榜加争议注记。"
          ],
          [
            "清役后公开听案",
            "G03　白芦新榜",
            "旧榜改刻，个人录声不上公堂。"
          ],
          [
            "重接后强行公演",
            "G04　满堂应到",
            "旧榜改刻，强演被记作一次新的侵害。"
          ]
        ]
      },
      {
        "kind": "note",
        "data": "任何终局都不复活死者。选项没有倒计时，旁证缺失只关闭依赖它的公开听案，不能把玩家推去强演。"
      }
    ]
  },
  {
    "id": "H02",
    "unit": "终局",
    "page": 40,
    "title": "河上无声，给你留座",
    "lead": "G01 与 G02　同样让人脱身，两种不同的家祭",
    "body": [
      {
        "kind": "sub",
        "data": "G01　河上无声"
      },
      {
        "kind": "para",
        "data": "沈砚让重锤从最高一格落下来。母亲在铺里听见柜子轻轻一响，以为又要点名，把已经擦干的手在围裙上擦了第二遍。原来只是一直卡死的抽屉松开了。"
      },
      {
        "kind": "para",
        "data": "陆衡赶到镇上，问能不能再听女儿应一次。他手里还留着那截便携副筒，上面只有“我割的”。玩家可以陪他听完，也可以把断掉的短刀递过去。余下的纸证仍可追责，但旧案公议已失去最完整的同步演示，河边竖起一块待考的说明牌。"
      },
      {
        "kind": "para",
        "data": "若击落总鼓前看过祖父最后工票，片尾沈砚照着工票上的笔迹，补全那只欠了一趟船的圈。若只收起工票而没展开，他在回家路上读，母亲握着他的手画完最后半圈。"
      },
      {
        "kind": "sub",
        "data": "G02　给你留座"
      },
      {
        "kind": "para",
        "data": "沈砚卸掉动作轮的齿，再把十二份声音分封。有人拿走，有人让当场洗掉，有人托听瓦斋一直保管到自己的孩子成年。罗伊请你当着她的面把封口摁平，然后自己取走了那张不许挂出来的照片。"
      },
      {
        "kind": "para",
        "data": "陆衡在乡约所加了一行口供。旧赔付榜仍在，旁边挂了一张有十二个签名位置的复议纸。愿意签的人自己签，剩下的格子空着。没人再替他们填。"
      },
      {
        "kind": "quote",
        "data": "除夕，乔苇拎着一篓河虾上门。她在门口站了半天，问：“今年还给他们盛饭么？”母亲说：“盛啊。等饭凉了，你跟小满一人吃一碗。”"
      },
      {
        "kind": "note",
        "data": "余波玩法以铺内封存、逐户交还和家祭为主。回到帝陵只剩空听案桌，已交还的声音不能在图鉴里无限播放。"
      }
    ]
  },
  {
    "id": "H03",
    "unit": "终局",
    "page": 41,
    "title": "白芦新榜，满堂应到",
    "lead": "G03 与 G04　一次有人证的听案，一次强迫所有人作证",
    "body": [
      {
        "kind": "sub",
        "data": "G03　白芦新榜"
      },
      {
        "kind": "para",
        "data": "水尺证明平驳超载，宽边玻璃片证明缆线缠住门轮，陆衡的签单把决定拖驳的人写清楚。沈砚把三轨顺序投在纸屏上，用十二只空木手代替活人。每一只手松开，纸屏背后就升起一小块门板。最后一只木手过去时，全场听见绳索断开的声音。"
      },
      {
        "kind": "para",
        "data": "陆衡交出归舟号印信，在旧榜下写“奉我签单拖驳”。给陆荷的说明只添了八个字，“断缆启门，救十二人”。乔苇解下手腕上的干布，自己把船撑过旧门口。坐在船尾的人终于敢往河里看。"
      },
      {
        "kind": "sub",
        "data": "G04　满堂应到"
      },
      {
        "kind": "para",
        "data": "沈砚把母筒带回泵房，重新接上本地短轴，用公秤棚的铜地板做最后一次重演。上场者知道要看翻案，没人告诉他们地板已经接通。留在公学的人不受影响。到场者的手臂同时抬起，没来的席位用木偶补齐。乔苇本想阻止，伸出的右手却又去扶十六岁的你。"
      },
      {
        "kind": "para",
        "data": "镇民终于相信当年那把刀救了人。接着有人问，刚才站在前排的那几个人为什么哭了。重演结束后，河务工拆掉现场短轴，沈砚洗掉十二格役印。新榜立起来的第二天，公秤棚外又贴出一张联名控诉。"
      },
      {
        "kind": "quote",
        "data": "乔苇把一根白桨搁在店门外。“你明明知道该拿这根桨的。”"
      },
      {
        "kind": "note",
        "data": "G04 的新控诉和当年救人可以同时成立。片尾公学保留空凳，到场名单按实写。复访无二次强演入口，不能靠买礼物冲掉此事。"
      }
    ]
  },
  {
    "id": "J01",
    "unit": "制作",
    "page": 42,
    "title": "谁在什么时候说得出真话",
    "lead": "知识边界　按玩家已核实的事实切换对白",
    "body": [
      {
        "kind": "table",
        "data": [
          [
            "进度",
            "可以写进笔录",
            "仍然只能写成疑问"
          ],
          [
            "开柜后",
            "铜鱼受潮发声，贺满仓会被拉动。",
            "祖父此刻是否活着？受影响的人是否只有旧同学？"
          ],
          [
            "K01",
            "鱼、轴双录，试音支路已经切断。",
            "谁接过试音簧？末格宽痕指什么？"
          ],
          [
            "仅 K02",
            "能分离命令与动作，货栈有新铜。",
            "单据不全，尚不能指认出资人。"
          ],
          [
            "仅 K03",
            "可单洗内圈，空筒有被人征用的迹象。",
            "不知道镜框尺寸，也不能复原原片。"
          ],
          [
            "K02 与 K03",
            "显纹纸、框距齐备，回店合照片。",
            "仍不知道是谁签的试放单。"
          ],
          [
            "K04",
            "认出试放人、旧照片裁口和新的四息空段。",
            "割缆时门后到底发生了什么？"
          ],
          [
            "北峡已停轮",
            "可返沉灯浦开检修龛，陆荷确实握刀。",
            "握刀不等于知道动机。不可在此发结局。"
          ],
          [
            "K05",
            "完成返航，找回两位失踪者，保管母筒。",
            "第十三声说了什么？哪一天的圣旨有效？"
          ],
          [
            "K06",
            "完成三轨复原，确认救人因果及旧朝错日。",
            "处置权交给玩家。旁证影响公示与追责。"
          ]
        ]
      },
      {
        "kind": "sub",
        "data": "三种笔录页角"
      },
      {
        "kind": "para",
        "data": "空圈是听来的话，半圈是自己看过的物件，实圈是用两种来源对过的事实。划去传闻时保留原句，并写清哪件证据推翻了它。不会因为玩家在上一周目知道答案，就替这一周目的沈砚提前下结论。"
      },
      {
        "kind": "note",
        "data": "K05 只在返航找人后写入。山顶停轮与找回母筒是两个独立状态，存档须保留中间阶段。"
      }
    ]
  },
  {
    "id": "J02",
    "unit": "制作",
    "page": 43,
    "title": "证据、后果与补取位置",
    "lead": "支线索引　同一编号代表同一事实，补取不叠加",
    "body": [
      {
        "kind": "table",
        "data": [
          [
            "凭证",
            "首次可得",
            "错过后的去处"
          ],
          [
            "E01　水尺",
            "沉灯浦后池",
            "从气龛反拓，找韩春核对。"
          ],
          [
            "E02　调运联",
            "乌牙关账台",
            "拓侧板底联，回泵房配残角。"
          ],
          [
            "E03　试书",
            "药谷旧总阀室",
            "守簿人交付的封套有抄件。"
          ],
          [
            "E04　宽边照",
            "回面台原片架",
            "砸镜后去照相馆取接触印样。"
          ],
          [
            "E05　初签",
            "绝梁祠运费册",
            "归舟号账房留有同号副联。"
          ],
          [
            "E06　三日拓",
            "帝陵三个日期原件",
            "终局前回听案堂，边室保留可拓石记。"
          ]
        ]
      },
      {
        "kind": "sub",
        "data": "由哪些人来承担后果"
      },
      {
        "kind": "para",
        "data": "公开翻案需要 E01、E04、E05，分别回答船有多重、绳在哪里、谁批的。追究杜秉文另看 E02、E03 和林厚自愿作证。三项齐全则立案调离，缺项则仅停用试工计划，稽核继续留任。E06 只决定府馆是否单开旧朝展，不影响救人。"
      },
      {
        "kind": "sub",
        "data": "谁能出现在公演里"
      },
      {
        "kind": "para",
        "data": "G04 的固定现场旧役是沈砚与乔苇。开场先救贺满仓，他来帮忙搬桌。林厚若决定作证，他来辨认单据。其余八人留在公学或家中。现场人缺几位就补几具木手，演出后记下受影响的具体名字。G03 全用木手，台上无人受役。"
      },
      {
        "kind": "note",
        "data": "杜秉文无论是否立案都拿不到可用的名筒。任何分支都不要把“完成所有收藏”当作听见第十三声的条件。"
      }
    ]
  },
  {
    "id": "J03",
    "unit": "制作",
    "page": 44,
    "title": "跨场景物件交接簿",
    "lead": "叙事连续性　每一次换手都要留得下痕迹",
    "body": [
      {
        "kind": "sub",
        "data": "钟、鱼、轴、筒各管一件事"
      },
      {
        "kind": "para",
        "data": "铜钟负责把试拍送进木岸，铜鱼留存个人答声，点名轴有十二格役印，三轨母筒则保存事故的完整现场。母筒的工台轨兼作点名轴的内芯，另两轨为缆轮与宽簧。K01 只能从外槽试听，K05 才能连同内芯取出，K06 在听案桌拆分。短轴和总鼓都不能无中生有地复制役印。"
      },
      {
        "kind": "sub",
        "data": "七年前的“开门”与今日的“强演”"
      },
      {
        "kind": "para",
        "data": "应声时旧闸只锁定十二个工位。学徒们第一次自己踩板，走进副拍，门才升起来。今日回放牵动的是那次亲身做过的动作。临水的旧廊已经塌入河底，踏着原路线走下去就会落水。回音会把人带向旧路，不能强迫他们说出别的话。"
      },
      {
        "kind": "sub",
        "data": "陆衡为什么有副筒却不能还原全场"
      },
      {
        "kind": "para",
        "data": "工台轨当年并压过一支便携薄筒，只覆盖门前半侧。坏掉的老簧在割缆时串进一句“我割的”，来源是近旁的宽簧。陆衡能从窗口取副筒，无法越过压死的检修龛取整轴。它能供人试听，无法单独驱动十二名学徒。"
      },
      {
        "kind": "sub",
        "data": "总鼓、地方短轴与收尾"
      },
      {
        "kind": "para",
        "data": "K05 后，完整役印只在沈砚保管的母筒内芯上，沿途隔振包裹。只有把内芯装上合适的驱动轴才会牵手。强演必须把它运回泵房。其他三条结局都在拆卸、毁坏或洗净内芯以后才返程。个人铜鱼可以继续说话，却不能独自控制人。"
      },
      {
        "kind": "note",
        "data": "若内芯被毁，不能再给出读取全部现场的交互。纸拓、修复簿和在场人的记述可留存，能读到的内容各自有限。"
      }
    ]
  },
  {
    "id": "J04",
    "unit": "制作",
    "page": 45,
    "title": "给画面、动画与声音的依据",
    "lead": "视觉母题　同一套器物，六种不同的空间读法",
    "body": [
      {
        "kind": "table",
        "data": [
          [
            "场景",
            "远处先认什么",
            "危险动作与听觉线索"
          ],
          [
            "听瓦斋",
            "烟褐木柜，蓝布帘缺了右下角",
            "柜脚把水震成圆纹。楼上传来账珠与脚步，屋内留足安静。"
          ],
          [
            "沉灯浦",
            "水绿断柱，竖排琥珀小灯",
            "先看链条拉直，后听水下闷撞。换气处有向上气泡。"
          ],
          [
            "乌牙关",
            "铁锈红，白粉格，街道横移",
            "楼基先抬再落，重锤拉长尾声。尘土下落表现推力。"
          ],
          [
            "南岸药谷",
            "蜡黄药纸，黑鳞沿墙聚散",
            "穗子向一边伏倒，蛇先缩腹。响铃仅在铜管被碰时出现。"
          ],
          [
            "镜山",
            "银灰片框，布面吃光",
            "真身打湿衣料，假影无水痕。剪臂有金属弹簧预响。"
          ],
          [
            "双阙峡",
            "靛色山雾，两排鞋底见白",
            "索结先绞紧，风声从桥下掠过。落靴后桥身有回弹。"
          ],
          [
            "长生帝陵",
            "漆黑木案，金冠，十二张空凳",
            "每道令落地前铜指先动。放下听针后保留人的呼吸。"
          ]
        ]
      },
      {
        "kind": "sub",
        "data": "在小屏上读危险"
      },
      {
        "kind": "para",
        "data": "主角出手至少能读出准备、接触和回收三个动作。首领有自己的受力与失衡，画面震动不能替代动作。屏幕上常驻的信息只保留当前环境危险、可用工具和退出路径。选中目标后再显示操作，触控区与画出来的图标可以分开定尺寸。"
      },
      {
        "kind": "note",
        "data": "一切靠声音判断的关键谜题都要有可读的纹路或运动对应。色盲模式按轮廓、序号和材质分辨，解谜不依赖音量或纯色差。"
      }
    ]
  },
  {
    "id": "J05",
    "unit": "制作",
    "page": 46,
    "title": "从哪一段开始做最划算",
    "lead": "首段可玩范围与后续验收　这里写的是目标，尚未实现",
    "body": [
      {
        "kind": "sub",
        "data": "第一段做到哪一帧"
      },
      {
        "kind": "para",
        "data": "从第一声点名开始，到玩家亲手掐断试音簧，回店看见两条可选去路为止。完成听瓦斋、河阶、渡亭、双池、名廊和灯母室。先做铜鱼的干湿对照、一次水位交换、撑篙翁和十二灯母两个遭遇，以及一次带物返店。只在地图上标出下一段的去向。"
      },
      {
        "kind": "sub",
        "data": "六个必须可以复查的场面"
      },
      {
        "kind": "para",
        "data": "开局两种顺序都能拿到名单。沉灯浦拆偶和借偶都能开栅。古城与药谷两种顺序都能合出影库入口。碎镜后仍能拿到宽边纸相。北峡停轮后存档能接着返航。强演前取消，仍能回到听案桌选择清役。"
      },
      {
        "kind": "sub",
        "data": "写新篇章之前先对这三件事"
      },
      {
        "kind": "para",
        "data": "新物件由谁制作，因何到了墓里，玩家带走后原处会留下什么？新异象用了哪个已有规则，玩家有没有机会在安全环境里验证一次？新人物是何时、从谁那里知道这件事的？"
      },
      {
        "kind": "sub",
        "data": "留给下一卷的门"
      },
      {
        "kind": "para",
        "data": "旧朝工班簿里有一张从未见过回砂的南方纸，记的是某家海船靠岸时替人购买的九扇门。纸上写着与沈家无关的姓名。这个案子可以引出去另一片地域，另一种失物，也可以只当作一段没有追完的传闻。"
      },
      {
        "kind": "note",
        "data": "本卷在白芦结清旧案。续作不能用祖父诈死、陆荷转生、隐藏的第十三名学徒或“其实一切是梦”撤销玩家在此作出的决定。"
      }
    ]
  }
]
```

## `project/dmb_sfx/tomb_audio.gd`

```gdscript
extends Node
signal cue_started(id:int)
signal bed_started(id:int)
var enabled=true
var _random := RandomNumberGenerator.new()
var _high_step := false
var _bed_level := -100.0
var dispatched:Dictionary={}
var _record_effect:AudioEffectRecord
var _record_bus=-1
## 盗墓笔录 • 18 个音效。作为 Autoload 加载，或挂在场景内的 Node。
## 每行依次为音频、最短间隔毫秒、同类并发上限、音高随机百分比。
const CUES = {
	1: [preload("audio/01_wood_tap.wav"), 75, 1, 3], # 木扣轻触
	2: [preload("audio/02_page_turn.wav"), 210, 1, 3], # 旧纸翻页
	3: [preload("audio/03_jade_clink.wav"), 275, 1, 2], # 古物入手
	4: [preload("audio/04_step_flagstone.wav"), 105, 2, 6], # 石板落脚
	5: [preload("audio/05_step_shallow.wav"), 115, 2, 5], # 浅水落脚
	6: [preload("audio/06_drip_chamber.wav"), 0, 1, 0], # 墓室滴水
	7: [preload("audio/07_wind_gorge.wav"), 0, 1, 0], # 峡谷穿风
	8: [preload("audio/08_coffin_slide.wav"), 600, 1, 2], # 棺盖推移
	9: [preload("audio/09_stone_gate.wav"), 680, 1, 2], # 石闸升降
	10: [preload("audio/10_gear_lock.wav"), 330, 1, 3], # 齿轮落锁
	11: [preload("audio/11_trap_snap.wav"), 150, 2, 4], # 暗刃弹出
	12: [preload("audio/12_blade_swing.wav"), 92, 2, 5], # 短刃挥空
	13: [preload("audio/13_solid_hit.wav"), 90, 2, 5], # 近身命中
	14: [preload("audio/14_serpent.wav"), 850, 1, 4], # 蛇群警告
	15: [preload("audio/15_guardian.wav"), 410, 1, 3], # 役偶重踏
	16: [preload("audio/16_heart_pair.wav"), 430, 1, 0], # 危急心跳
	17: [preload("audio/17_echo_fish.wav"), 550, 1, 0], # 铜鱼回砂
	18: [preload("audio/18_roll_bell.wav"), 1800, 1, 0], # 点名古钟
}

@export var bus_name: StringName = &"TombSFX"
@export_range(-48.0, 0.0, 0.5) var trim_db := -3.0
const MAX_ONESHOTS := 10
var _last: Dictionary = {}
var _active: Dictionary = {}
var _beds: Dictionary = {}
var _moves: Dictionary = {}
var _which := 0
var _pool_2d:Array[AudioStreamPlayer]=[]
var _pool_3d:Array[AudioStreamPlayer3D]=[]

func _ready()->void:
	if AudioServer.get_bus_index(bus_name)<0:
		AudioServer.add_bus()
		var idx=AudioServer.bus_count-1;AudioServer.set_bus_name(idx,bus_name);AudioServer.set_bus_send(idx,&"Master")
	set_presentation(true,80)
func set_presentation(on:bool,value:int)->void:
	var idx=AudioServer.get_bus_index(bus_name)
	enabled=on and value>0
	if idx>=0:
		AudioServer.set_bus_mute(idx,not enabled)
		AudioServer.set_bus_volume_db(idx,linear_to_db(maxf(.0001,float(value)/100.))-3.0)
	if not enabled:stop_all()
func _mark(id:int,bed:=false)->void:
	dispatched[id]=int(dispatched.get(id,0))+1
	if bed:bed_started.emit(id)
	else:cue_started.emit(id)
	if OS.get_environment("TOMB_AUDIO_QA")=="1":print("AUDIO ",id," ",("bed" if bed else "cue")," @",Time.get_ticks_msec())
func stop_oneshots()->void:
	for p in _active.keys():
		p.stop();_release(p)
	_last.clear()
func start_record()->void:
	if is_instance_valid(_record_effect):return
	_record_bus=0;_record_effect=AudioEffectRecord.new();_record_effect.format=AudioStreamWAV.FORMAT_16_BITS
	AudioServer.add_bus_effect(_record_bus,_record_effect);_record_effect.set_recording_active(true)
func finish_record(path:String)->bool:
	if not is_instance_valid(_record_effect):return false
	_record_effect.set_recording_active(false)
	var clip=_record_effect.get_recording();var ok=false
	if is_instance_valid(clip):ok=clip.save_to_wav(path)==OK
	for i in range(AudioServer.get_bus_effect_count(_record_bus)-1,-1,-1):
		if AudioServer.get_bus_effect(_record_bus,i)==_record_effect:AudioServer.remove_bus_effect(_record_bus,i);break
	_record_effect=null;return ok
func _volume(offset: float) -> float:
	return clampf(trim_db + offset, -70.0, 0.0)

func _bus() -> StringName:
	return bus_name if AudioServer.get_bus_index(bus_name) >= 0 else &"Master"

func _release(p:Node)->void:
	_active.erase(p)
	if is_instance_valid(p) and p.playing:p.stop()
func _finished(p:Node)->void:
	if is_instance_valid(p) and not p.playing:_active.erase(p)
func _voice(world:bool)->Node:
	if world:
		for p in _pool_3d:
			if not _active.has(p):return p
		var p=AudioStreamPlayer3D.new();p.unit_size=4.;p.max_distance=30.;add_child(p)
		p.finished.connect(_finished.bind(p));_pool_3d.append(p);return p
	for p in _pool_2d:
		if not _active.has(p):return p
	var p=AudioStreamPlayer.new();add_child(p);p.finished.connect(_finished.bind(p));_pool_2d.append(p);return p

func play_cue(id: int, source: Node3D = null, offset_db: float = 0.0, speed: float = 1.0) -> bool:
	# 传入位置节点时，采样触发瞬间的世界位置，避免随刀臂甩动音源。
	if not enabled or not CUES.has(id) or id == 6 or id == 7 or not is_inside_tree():
		return false
	var spec: Array = CUES[id]
	var now := Time.get_ticks_msec()
	if id in [4,5] and now - int(_last.get(0, -10000)) < 75:
		return false
	if now - int(_last.get(id, -10000)) < int(spec[1]):
		return false
	if _active.values().count(id) >= int(spec[2]):
		return false
	if _active.size() >= MAX_ONESHOTS:
		if id != 18:
			return false
		var old: Node = _active.keys()[0]
		old.stop()
		_release(old)
	var world := is_instance_valid(source) and source.is_inside_tree()
	var p=_voice(world)
	var variation := float(spec[3]) * 0.01
	p.stream = spec[0]
	p.bus = _bus()
	var jitter := _random.randf_range(-variation, variation)
	if id in [4,5]:
		_last[0] = now
		_high_step = not _high_step
		jitter = _random.randf_range(0.25, 0.95) * variation * (1.0 if _high_step else -1.0)
		offset_db -= _random.randf_range(0.0, 1.4)
	p.volume_db = _volume(offset_db)
	p.pitch_scale = clampf(speed, 0.70, 1.40) * (1.0 + jitter)
	if world:
		p.global_position = source.global_position
	_active[p] = id
	_last[id] = now
	p.play()
	_mark(id)
	return true

func _bed(id: int) -> AudioStreamPlayer:
	if _beds.has(id):
		return _beds[id]
	var sample: AudioStreamWAV = CUES[id][0].duplicate()
	sample.loop_mode = AudioStreamWAV.LOOP_FORWARD
	sample.loop_begin = 0
	sample.loop_end = roundi(sample.get_length() * sample.mix_rate)
	var p := AudioStreamPlayer.new()
	p.stream = sample
	p.volume_db = -70.0
	add_child(p)
	_beds[id] = p
	return p

func ambience(id: int, fade_seconds: float = 0.7, offset_db: float = 0.0) -> bool:
	# 只在区域切换时调用。0 回到安静，6 墓室，7 峡谷。
	if id not in [0, 6, 7] or not is_inside_tree() or (not enabled and id!=0):
		return false
	if id == _which and (id == 0 or is_equal_approx(_bed_level, offset_db)):
		return true
	var changed := id != _which
	_bed_level = offset_db
	_which = id
	if id != 0:
		_bed(id)
		if changed:_mark(id,true)
	for k in _beds.keys():
		var p: AudioStreamPlayer = _beds[k]
		if _moves.has(k):
			_moves[k].kill()
		if k == id:
			p.bus = _bus()
			if not p.playing:
				p.volume_db = -70.0
				p.play()
		elif not p.playing:
			continue
		var tween := create_tween()
		_moves[k] = tween
		var target := _volume(offset_db) if k == id else -70.0
		# 在线性振幅上缓变，避免用分贝插值造成切换中间过静。
		tween.tween_method(_set_amp.bind(p), db_to_linear(p.volume_db), db_to_linear(target), maxf(0.02, fade_seconds))
		if k != id:
			tween.tween_callback(p.stop)
	return true

func _set_amp(v: float, p: AudioStreamPlayer) -> void:
	p.volume_db = linear_to_db(maxf(0.0001, v))

func stop_cue(id: int) -> void:
	if id == 6 or id == 7:
		if _which == id:
			ambience(0, 0.15)
		return
	for p in _active.keys():
		if _active[p] == id:
			p.stop()
			_release(p)

func stop_all() -> void:
	for t in _moves.values():
		t.kill()
	_moves.clear()
	for p in _beds.values():
		p.stop()
		p.volume_db = -70.0
	_which = 0
	_bed_level = -100.0
	_high_step = false
	for p in _active.keys():
		p.stop()
		_release(p)
	_last.clear()

func _exit_tree()->void:
	for t in _moves.values():
		if is_instance_valid(t):t.kill()
	_moves.clear()
	for p in _beds.values():
		if is_instance_valid(p):p.stop();p.stream=null
	_beds.clear()
	for p in _pool_2d:
		if is_instance_valid(p):p.stop();p.stream=null
	for p in _pool_3d:
		if is_instance_valid(p):p.stop();p.stream=null
	_pool_2d.clear();_pool_3d.clear();_active.clear()
	if is_instance_valid(_record_effect):
		_record_effect.set_recording_active(false);_record_effect=null

# QA uses the same graceful stop sequence as the release application's close.
# The mixer must finish releasing playback voices before SceneTree teardown.
func qa_shutdown(code:int)->void:
	stop_all()
	await get_tree().create_timer(.20).timeout
	get_tree().quit(code)

```

## `project/endings.gd`

```gdscript
extends RefCounted
class_name HearingDecision
const RESULTS:Dictionary={
	"G01":{"name":"河上无声","text":"总鼓与装入的母筒一并损毁。原声不能重播，拓本和零散旧声仍在。"},
	"G02":{"name":"给你留座","text":"各人按自己的意愿拿回或洗去私有声段，旧榜加上争议注记。乔苇不必公开重演。"},
	"G03":{"name":"白芦新榜","text":"公秤棚用十二只木手演示公开证据，旧榜据此改刻。个人留声不被公开。"},
	"G04":{"name":"满堂应到","text":"强行公演，旧榜得以改刻，但强演本身被记成一次新的侵害。受役者各自保有异议。"}
}
var result:String=""
var pending_public:bool=false
var confirm_level:int=0
var affected:Array[String]=[]
var complaints:Dictionary={}
var independent:Array[String]=[]
var private_decisions:Dictionary={}
func ready(flags:Dictionary)->bool:return bool(flags.get("FINAL_READY",false)) and bool(flags.get("K06",false))
func can_public(flags:Dictionary)->bool:
	return ready(flags) and bool(flags.get("E01",false)) and bool(flags.get("E04",false)) and bool(flags.get("E05",false))
func request_public(flags:Dictionary)->bool:
	if result!="" or not can_public(flags):return false
	pending_public=true;return true
func warning(flags:Dictionary)->Array[String]:
	var who:Array[String]=["乔苇","沈砚"]
	if flags.get("HE_FIRST",false):who.append("贺满仓")
	if flags.get("LIN_TESTIFIES",false):who.append("林厚")
	return who
func make(kind:String,flags:Dictionary,at_town:bool=false)->bool:
	if result!="" or not RESULTS.has(kind) or not ready(flags):return false
	if kind=="G03" and (not at_town or not pending_public or not can_public(flags)):return false
	if kind=="G04":
		if confirm_level<2:return false
		affected=warning(flags)
		for person in affected:complaints[person]="不同意被代为决定；记录其独立异议。"
	if kind=="G02":
		private_decisions={"乔苇":"保留私有声段，拒绝公开重演","罗伊":"洗掉自己的旧声，保留人物纸船","林厚":"本人选择是否出面，不代替其回答","沈砚":"承认旧证词的不完整"}
	result=kind;pending_public=false;confirm_level=0
	independent=["杜秉文立案调离" if flags.get("E02",false) and flags.get("E03",false) and flags.get("LIN_TESTIFIES",false) else "停用试工计划，杜秉文留任","府馆单开旧朝展" if flags.get("E06",false) else "不单开展旧朝展"]
	return true
func confirm_forced(flags:Dictionary)->bool:
	if result!="" or not ready(flags):return false
	confirm_level=mini(2,confirm_level+1)
	return true
func cancel()->void:confirm_level=0
func snapshot()->Dictionary:
	return {"result":result,"pending":pending_public,"confirm":confirm_level,"affected":affected.duplicate(),"complaints":complaints.duplicate(true),"independent":independent.duplicate(),"private":private_decisions.duplicate(true)}
func restore(d:Dictionary)->void:
	var v:String=str(d.get("result",""))
	result=v if RESULTS.has(v) else ""
	pending_public=bool(d.get("pending",false)) and result==""
	confirm_level=0 # never carry an unfinished forced-consent click across restarts
	affected.clear();independent.clear()
	for n in d.get("affected",[]):affected.append(str(n))
	for n in d.get("independent",[]):independent.append(str(n))
	complaints=d.get("complaints",{}).duplicate(true) if d.get("complaints") is Dictionary else {}
	private_decisions=d.get("private",{}).duplicate(true) if d.get("private") is Dictionary else {}

```

## `project/export_presets.cfg`

```ini
[preset.0]
name="Android"
platform="Android"
runnable=true
dedicated_server=false
custom_features=""
export_filter="all_resources"
include_filter="data/*.json"
exclude_filter="demo/*,qa/*,dmb_sfx/docs/*"
export_path=""
patches=PackedStringArray()
encryption_include_filters=""
encryption_exclude_filters=""
encrypt_pck=false
encrypt_directory=false

[preset.0.options]
custom_template/debug=""
custom_template/release=""
gradle_build/use_gradle_build=false
gradle_build/gradle_build_directory=""
gradle_build/android_source_template=""
architectures/armeabi-v7a=false
architectures/arm64-v8a=true
architectures/x86=false
architectures/x86_64=true
version/code=232
version/name="2.3.2"
package/unique_name="com.qix.daomubilu"
package/name="盗墓笔录"
package/signed=true
package/app_category=0
package/retain_data_on_uninstall=false
package/exclude_from_recents=false
package/show_in_android_tv=false
package/show_in_app_library=true
launcher_icons/main_192x192="res://assets/ui/icon.png"
launcher_icons/adaptive_foreground_432x432="res://assets/ui/icon.png"
launcher_icons/adaptive_background_432x432=""
screen/immersive_mode=true
screen/support_small=true
screen/support_normal=true
screen/support_large=true
screen/support_xlarge=true
screen/background_color=Color(0.028,0.024,0.02,1)
permissions/internet=false
permissions/vibrate=false

```

## `project/lantern_prefs.gd`

```gdscript
extends RefCounted
class_name LanternPreferences
const PATH:="user://lantern_preferences.json"
var enabled:bool=true
var volume:int=80
var quality:int=1
func read(path:String=PATH)->void:
	if not FileAccess.file_exists(path):return
	var f:=FileAccess.open(path,FileAccess.READ)
	if f==null or f.get_length()>8192:return
	var parser:=JSON.new()
	if parser.parse(f.get_as_text())!=OK:return
	var d=parser.data
	if not d is Dictionary:return
	enabled=bool(d.get("enabled",true));volume=clampi(int(d.get("volume",80)),0,100);quality=clampi(int(d.get("quality",1)),0,2)
func write(path:String=PATH)->bool:
	var f:=FileAccess.open(path+".tmp",FileAccess.WRITE)
	if f==null:return false
	f.store_string(JSON.stringify({"enabled":enabled,"volume":volume,"quality":quality}));f.flush();f.close()
	return DirAccess.rename_absolute(ProjectSettings.globalize_path(path+".tmp"),ProjectSettings.globalize_path(path))==OK
func apply(audio)->void:
	audio.set_presentation(enabled,volume)
	Engine.max_fps=[30,45,60][quality]

```

## `project/lantern_view.gd`

```gdscript
extends "res://main.gd"
## Optional exploration and encounter presentation, retaining the parent game state.
const WAREHOUSE=preload("res://assets/shop.png")
const GUIDE=preload("res://assets/guide.png")
const BOSS=preload("res://assets/ferryman.png")
const COVER=preload("res://assets/ui/cover.png")
const PANEL_ART=preload("res://assets/ui/bronze_panel.jpg")
const TITLE_FONT=preload("res://assets/Display.otf")
const EXPLORE_ICONS:Dictionary={
	"bag":preload("res://assets/ui/explore/bag.png"),
	"map":preload("res://assets/ui/explore/map.png"),
	"food":preload("res://assets/ui/explore/food.png"),
	"log":preload("res://assets/ui/explore/log.png")
}
const STONE_FACE=preload("res://assets/tiles/t00.png")
const ENTRY:=148.
const SIDE:=76.
const ACTION_TIME:=.17
const START:=Vector2i(7,15)
const SEA:=Color("#86bdb4")
const RUST:=Color("#e79873")
const FAINT:=Color("#b5a891")
const DARK:=Color("#131514")
var canvas_center:=Vector2.ZERO
var anchor:=Vector2.ZERO
var foot_delay:=0.
var return_cost:=0
var _return_route:Array[Vector2i]=[]
var _return_stamp:String=""
var _return_budget_stamp:String=""
var return_warning:String=""
var return_known:bool=false
var amb_on:=true
var _heart_clock:=0.
var _current_mix:=""
var _beam:Texture2D
var _pos:=Vector2i(-1,-1)
var _area:=""
var _last_gate:=false
var _platform:=false
var _last_mech:=-1
var _sleeping:=false
var touch_router:=preload("res://touch_router.gd").new()
var prefs:=preload("res://lantern_prefs.gd").new()
var prefs_path:String="user://lantern_preferences.json"
var has_save:bool=false
var preference_return:String="title"
var previous_surface:String="town"
var motion:=preload("res://actor_motion.gd").new()
var battle_pose_hold:float=0.
var enemy_attack_art:Dictionary={}
var enemy_anim_clock:float=0.
var enemy_active:Dictionary={}
var hit_audio_clock:float=-1.
var enemy_audio_clock:float=-1.
var enemy_audio_id:int=15
var last_skill:String=""
var skill_clock:float=0.
var last_target:int=-1
var biome_textures:Array[Texture2D]=[]
var south_tiles:Array[Texture2D]=[]
var _last_save_msec:int=0
var save_write_count:int=0
var layout_helper:=preload("res://mobile_layout.gd")
var draw_stats:Dictionary={"visible_candidates":0,"map_draws":0}
var progress_cache_key:String=""
var progress_percent:int=0
var _sight_key:String=""
var _sight_cache:Dictionary={}
var _fit_scale:float=1.
var _user_paused:bool=false
var _press_target:String=""
var _press_context:String=""
var _press_cell:Vector2i=Vector2i.ZERO
var _press_region:String=""
# Quick release still walks exactly one cell; a deliberate long hold repeats
# at walking-animation cadence, not at render rate or OS key-repeat rate.
const HOLD_DELAY:=.29
const HOLD_REPEAT:=.19
var _hold_dir:String=""
var _hold_deadline:int=0
var _hold_saved_at:int=0
var _hold_consumed:bool=false
var _holding_step:bool=false
var _hold_dirty:bool=false

func flush_held_progress()->void:
	if _hold_dirty:save_progress()
	_hold_dirty=false

func stop_direction_repeat()->void:
	_hold_dir=""
	flush_held_progress()

func clear_direction_hold()->void:
	stop_direction_repeat();_hold_deadline=0;_hold_consumed=false

func repeat_direction(_delta:float)->void:
	if _hold_dir.is_empty():return
	if ui_mode!="map" or region_id!=_press_region or touch_router.cancelled or (touch_router.pointer<0 and not touch_router.mouse):
		stop_direction_repeat();return
	# Monotonic time works on lower-frame-rate Android devices too; never
	# catch up by teleporting or running multiple steps in one render.
	var now:=Time.get_ticks_msec()
	if now<_hold_deadline:return
	_hold_consumed=true
	_hold_deadline=now+roundi(HOLD_REPEAT*1000.)
	var dir:Vector2i={"方向:上":Vector2i.UP,"方向:下":Vector2i.DOWN,"方向:左":Vector2i.LEFT,"方向:右":Vector2i.RIGHT}.get(_hold_dir,Vector2i.ZERO)
	var next:=player+dir
	if dir==Vector2i.ZERO or not accessible(next) or lamp<=0:
		message="前方无法通行，或灯油不足。";stop_direction_repeat();queue_redraw();return
	var danger:=route_hazard(next)
	if not danger.is_empty():
		message=danger+"，长按已停步；短按可主动探索。";stop_direction_repeat();queue_redraw();return
	path.clear();path_stop_notice=""
	_holding_step=true
	var moved:=step_to(next)
	_holding_step=false
	if not moved:stop_direction_repeat()
	queue_redraw()


func _ready()->void:
	super._ready()
	location_art["shop"]=WAREHOUSE
	for i in range(32):biome_textures.append(load("res://assets/biome/b%02d.jpg"%i))
	for i in range(20):south_tiles.append(load("res://assets/south/tile%02d.jpg"%i))
	for id in ["pole","lamp","city_mini","city_guard","snake_mini","snake_guard","mirror_mini","mirror_guard","bridge_mini","bridge_guard","imperial_mini","imperial_guard","m","city_mob","snake_mob","mirror_mob","bridge_mob","imperial_mob"]:
		enemy_attack_art[id]=load("res://assets/enemies/attack/"+id+".jpg")
	for id in ["m","city_mob","snake_mob","mirror_mob","bridge_mob","imperial_mob"]:
		battle_art[id]=load("res://assets/enemies/mobs/"+id+".jpg")
	enemy_attack_art["mirror_echo"]=enemy_attack_art["mirror_mob"]
	enemy_attack_art["lamp_shard"]=enemy_attack_art["lamp"]
	enemy_attack_art["imperial_order"]=enemy_attack_art["imperial_mob"]
	texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	var im:=Image.create(192,192,false,Image.FORMAT_RGBA8)
	for y in 192:
		for x in 192:
			var rr:=Vector2(x-95.5,y-95.5).length()/95.5
			im.set_pixel(x,y,Color(1,1,1,pow(maxf(0.,1.-rr),2.1)))
	_beam=ImageTexture.create_from_image(im)
	_current_mix=""
	if not qa:
		prefs.read(prefs_path);amb_on=prefs.enabled;prefs.apply(TombAudio)
		has_save=not saves.read(save_path).is_empty()
		previous_surface=surface
		ui_mode="title"
	mix_zone()
	get_viewport().size_changed.connect(apply_safe_fit)
	apply_safe_fit()

func mix_zone()->void:
	if qa or _sleeping or not amb_on or not TombAudio.enabled:return
	var key:String=surface+"/"+region_id+"/"+ui_mode
	if _current_mix==key:return
	_current_mix=key
	var bed:=0 if surface=="town" or ui_mode in ["ending","title","settings","new_confirm"] else (7 if region_id=="T05" else 6)
	TombAudio.ambience(bed,.55,-16. if ui_mode=="battle" else -10.)

func apply_safe_fit()->void:
	if not OS.has_feature("android") and not OS.has_feature("ios"):return
	var rect:=DisplayServer.get_display_safe_area()
	var physical:=Vector2(DisplayServer.window_get_size())
	var fit:Dictionary=layout_helper.fit(get_viewport_rect().size,physical,Rect2(Vector2(rect.position),Vector2(rect.size)))
	_fit_scale=float(fit.scale);scale=Vector2.ONE*_fit_scale;position=fit.offset;queue_redraw()

func _notification(what:int)->void:
	if not is_node_ready():return
	if what in [NOTIFICATION_APPLICATION_PAUSED,NOTIFICATION_APPLICATION_FOCUS_OUT]:
		path.clear()
		touch_router.clear();_press_target="";_press_context="";clear_direction_hold()
		hit_audio_clock=-1.;enemy_audio_clock=-1.;enemy_active.clear()
		save_progress()
		_sleeping=true
		_current_mix=""
		TombAudio.stop_all()
	elif what in [NOTIFICATION_APPLICATION_RESUMED,NOTIFICATION_APPLICATION_FOCUS_IN]:
		_sleeping=false
		mix_zone()
	elif what==NOTIFICATION_WM_GO_BACK_REQUEST:
		path.clear()
		touch_router.clear();_press_target="";_press_context="";clear_direction_hold()
		if ui_mode not in ["map","battle","town","title"] and buttons.has("返回"):handle_button("返回")

func _process(delta:float)->void:
	if _sleeping:return
	foot_delay=maxf(0.,foot_delay-delta)
	motion.tick(delta)
	battle_pose_hold=maxf(0.,battle_pose_hold-delta)
	if ui_mode=="battle_result" and battle_pose_hold>0.:queue_redraw()
	enemy_anim_clock=maxf(0.,enemy_anim_clock-delta)
	skill_clock=maxf(0.,skill_clock-delta)
	if hit_audio_clock>=0.:
		hit_audio_clock-=delta
		if hit_audio_clock<=0.:TombAudio.play_cue(13,null,-3.);hit_audio_clock=-1.
	if enemy_audio_clock>=0.:
		enemy_audio_clock-=delta
		if enemy_audio_clock<=0.:TombAudio.play_cue(enemy_audio_id);enemy_audio_clock=-1.
	repeat_direction(delta)
	super._process(delta)
	var adjust:=int(region_mech.get("position",0))
	if region_id!=_area or player!=_pos or _last_gate!=gate_open or _platform!=platform_ready or _last_mech!=adjust:
		_last_gate=gate_open
		_platform=platform_ready
		_last_mech=adjust
		if _area==region_id and player.distance_to(_pos)==1.0:
			foot_delay=ACTION_TIME
			motion.step(player-_pos,ACTION_TIME)
		else:foot_delay=0.;motion.direction=last_facing
		_area=region_id
		_pos=player

	mix_zone()
	if not qa and amb_on:
		_heart_clock-=delta
		if ui_mode in ["map","battle"] and party.members[party.selected()].hp<=20:
			if _heart_clock<=0.:
				TombAudio.play_cue(16,null,-9.)
				_heart_clock=1.44
		elif _heart_clock>0.:
			_heart_clock=0.
			TombAudio.stop_cue(16)

func hit_target(p:Vector2)->String:
	for k in buttons:
		if (buttons[k] as Rect2).has_point(p):return str(k)
	if ui_mode=="map" and map_rect.has_point(p):
		var goal:=player+Vector2i(((p-anchor)/SIDE).round())
		return "格:%d,%d"%[goal.x,goal.y]
	return ""

func _unhandled_input(event:InputEvent)->void:
	if _sleeping:return
	if event is InputEventKey:
		super._unhandled_input(event)
		return
	var pressing:bool=(event is InputEventScreenTouch or (event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_LEFT)) and event.pressed
	if pressing and touch_router.pointer<0 and not touch_router.mouse:
		_press_target=hit_target(to_local(event.position))
		_press_context=ui_mode
		_press_cell=player;_press_region=region_id
		clear_direction_hold()
		if ui_mode=="map" and _press_target.begins_with("方向:"):
			_hold_dir=_press_target;_hold_saved_at=Time.get_ticks_msec();_hold_deadline=_hold_saved_at+roundi(HOLD_DELAY*1000.);path.clear();path_stop_notice=""
		queue_redraw()
	# Leaving the physical key cancels the hold even before the generic
	# drag-distance threshold, so sliding across buttons cannot keep walking.
	var original_motion:bool=(event is InputEventScreenDrag and event.index==touch_router.pointer) or (event is InputEventMouseMotion and touch_router.mouse)
	if original_motion and not _hold_dir.is_empty() and hit_target(to_local(event.position))!=_press_target:
		touch_router.cancelled=true;stop_direction_repeat()
	var p=touch_router.take(event,ui_mode)
	if touch_router.cancelled:_press_target="";stop_direction_repeat();queue_redraw()
	if p is Vector2:
		var local:=to_local(p)
		var target:=hit_target(local)
		var accepted:=not _press_target.is_empty() and target==_press_target and ui_mode==_press_context
		if target=="交互" and (player!=_press_cell or region_id!=_press_region):accepted=false
		var was_hold:=_hold_consumed
		_press_target="";_press_context="";clear_direction_hold();queue_redraw()
		if accepted and not was_hold:tap_at(local)
	elif touch_router.pointer<0 and not touch_router.mouse:
		_press_target="";_press_context="";clear_direction_hold()

func tap_at(p:Vector2)->void:
	queue_redraw()
	if buttons.has("声音") and buttons["声音"].has_point(p):
		amb_on=not amb_on
		_current_mix=""
		prefs.enabled=amb_on;prefs.apply(TombAudio)
		if not qa:prefs.write(prefs_path)
		mix_zone()
		return
	if ui_mode=="map" and region_id=="T01" and cell(player)=="C" and coffin_open and buttons.has("交互") and buttons["交互"].has_point(p):
		handle_button("行囊");return
	# Draw order is intentional: controls take precedence over the dungeon map.
	for k in buttons:
		if (buttons[k] as Rect2).has_point(p):
			if k.begins_with("战斗:") and k!="战斗:flee" and battle_pose_hold>0.:
				message="动作尚未收势，稍候再选。";return
			handle_button(k);return
	if ui_mode=="map" and map_rect.has_point(p):
		var goal:=player+Vector2i(((p-anchor)/SIDE).round())
		queue_travel(goal);move_clock=ACTION_TIME

func save_progress(force:bool=false)->bool:
	if ui_mode in ["title","new_confirm"] or (ui_mode=="settings" and preference_return in ["title","battle","sluice_duel"]):return false
	var ok:bool=super.save_progress(force)
	if ok:_last_save_msec=Time.get_ticks_msec();save_write_count+=1
	return ok

func save_after_step()->bool:
	# Both queued walks and held direction use the same bounded autosave
	# cadence. Slide/release/block/focus loss flushes the held final cell.
	# Story / purchases / single-tap steps still save immediately.
	if _holding_step:
		_hold_dirty=true
		var now:=Time.get_ticks_msec()
		if now-_hold_saved_at<1200:return false
		_hold_saved_at=now
		var ok:=save_progress()
		if ok:_hold_dirty=false
		return ok
	if path.is_empty() or Time.get_ticks_msec()-_last_save_msec>=1200:return save_progress()
	return false

func reset_new_game()->bool:
	if has_save and FileAccess.file_exists(save_path):
		if DirAccess.copy_absolute(ProjectSettings.globalize_path(save_path),ProjectSettings.globalize_path(save_path+".before_new"))!=OK:
			message="旧档备份失败，未开始新游戏。";return false
	party=preload("res://party.gd").new();shop=preload("res://shop.gd").new();hearing=preload("res://endings.gd").new()
	world_flags.clear();region_states.clear();route_choices.clear();resolved.clear();relics.clear();region_mech=regions.initial()
	region_id="T01";surface="town";ui_mode="town";player=entry_point();visited.clear();extension_records.clear()
	gate_open=false;coffin_open=false;trap_seen=false;evidence=false;platform_ready=false;check_valve=false;front_level=2;back_level=0;oxygen=100
	path.clear();reveal();message="白芦镇 · 听瓦斋。雨中响起第十三声。"
	has_save=save_progress() or has_save
	_current_mix="";mix_zone();return true

func handle_button(k:String)->void:
	queue_redraw()
	if ui_mode=="map" and k.begins_with("方向:"):
		var dirs={"上":Vector2i.UP,"下":Vector2i.DOWN,"左":Vector2i.LEFT,"右":Vector2i.RIGHT}
		var d:Vector2i=dirs.get(k.substr(3),Vector2i.ZERO)
		path.clear()
		if d!=Vector2i.ZERO and not step_to(player+d):message="前方无法通行，或灯油不足。"
		return
	if ui_mode=="map" and k=="快捷吃粮":
		path.clear()
		if party.use_food(party.selected()):message="吃下干粮，饱食度%d。"%party.satiety;TombAudio.play_cue(3);save_progress()
		else:message="干粮不足，或饱食和体力已满。"
		return
	if ui_mode=="map" and k=="交互":path.clear()
	if k=="设置":
		preference_return=ui_mode;ui_mode="settings";path.clear();touch_router.clear();hit_audio_clock=-1.;enemy_audio_clock=-1.;_current_mix="";return
	if ui_mode=="title":
		match k:
			"继续": 
				if not load_progress():message="无有效存档，请开启新旅程。"
				else:has_save=true;_current_mix="";mix_zone()
			"新旅程":
				if has_save:ui_mode="new_confirm"
				else:reset_new_game()
		return
	if ui_mode=="new_confirm":
		if k=="确认新档":reset_new_game()
		elif k=="返回":ui_mode="title"
		return
	if ui_mode=="settings":
		match k:
			"声音开关":prefs.enabled=not prefs.enabled
			"音量加":prefs.volume=mini(100,prefs.volume+10)
			"音量减":prefs.volume=maxi(0,prefs.volume-10)
			"低画质":prefs.quality=0
			"中画质":prefs.quality=1
			"高画质":prefs.quality=2
			"返回":ui_mode=preference_return
			"返回标题":
				if preference_return not in ["title","battle","sluice_duel"]:
					ui_mode=preference_return;save_progress();has_save=not saves.read(save_path).is_empty();ui_mode="title";path.clear()
		amb_on=prefs.enabled;prefs.apply(TombAudio)
		if not qa:prefs.write(prefs_path)
		_current_mix="";mix_zone();return
	super.handle_button(k)

func start_battle(kind:String)->bool:
	battle_pose_hold=0.;enemy_anim_clock=0.;enemy_active.clear();skill_clock=0.;last_skill=""
	return super.start_battle(kind)

func play_battle(action:String)->void:
	var id:String=battle.actor()
	var old_round:int=battle.round_no
	last_target=battle.target
	var before:Dictionary={}
	for member in party.roster:before[member]=int(party.members[member].hp)
	var serial:int=battle.action_serial
	super.play_battle(action)
	if serial==battle.action_serial:return
	if action in ["attack","skill"]:
		motion.trigger(id,"attack",.52);battle_pose_hold=.52
		if battle.last_damage>0:hit_audio_clock=.20
		if action=="skill":last_skill=id;skill_clock=.50
	elif action in ["guard","charge"]:
		motion.trigger(id,"guard",.24);battle_pose_hold=.24
	for member in party.roster:
		var hp_now:int=party.members[member].hp
		if hp_now<int(before.get(member,hp_now)):
			var down:bool=hp_now<=0 or (battle.outcome=="defeat" and hp_now<=1)
			motion.trigger(member,"down" if down else "hurt",.82 if down else .48)
			battle_pose_hold=maxf(battle_pose_hold,.50)
	if battle.round_no!=old_round:
		enemy_active.clear()
		for ev in battle.last_enemy_events:
			enemy_active[ev.index]=ev.phase
			if ev.phase=="impact":
				enemy_audio_id=14 if str(ev.id).begins_with("snake") else 15
				enemy_audio_clock=.36
		enemy_anim_clock=.72;battle_pose_hold=maxf(battle_pose_hold,.72);queue_redraw()

func draw_team_poses(y:float)->void:
	var n:int=party.roster.size()
	var width:=minf(102.,(screen.x-36.)/maxi(1,n))
	for i in range(n):
		var id:String=party.roster[i]
		var info:Dictionary=motion.pose(id,int(party.members[id].hp))
		var p:=Vector2(screen.x*.5+(i-(n-1)*.5)*width,y)+Vector2(info.offset)
		var size:=width*float(info.scale)
		dot(p+Vector2(0,size*.32),size*.32,Color(0,0,0,.32))
		sprite(info.get("texture",motion.COMBAT),Rect2(p-Vector2.ONE*size*.5,Vector2.ONE*size),Color.WHITE,info.frame)
		if info.state=="hurt":paint(Rect2(p-Vector2.ONE*size*.42,Vector2.ONE*size*.84),Color(.7,.15,.10,.11))

func location()->String:
	if surface=="town":return str({"shop":"听瓦斋","supplies":"补给铺","ferry":"渡口","ledger":"账簿"}.get(ui_mode,"镇街"))
	if ui_mode=="battle":return "交锋"
	if region_id!="T01":return "探查"
	if player.y<=3:return "北棺室"
	if player.y<9:return "石龛" if player.x>8 else "前池"
	if player.y<13:return "排水栅" if player.x>8 else "名廊"
	return "倒渡亭"

func flood(c:Vector2i)->bool:
	return cell(c) in ["~","F"] or (south_regions.deep(region_id) and cell(c)!="#" and not south_regions.deep_air(region_id,cell(c),region_mech))

func _exit_tree()->void:
	if is_instance_valid(TombAudio):TombAudio.stop_all()

func _draw()->void:
	if ui_mode in ["title","new_confirm","settings"]:
		screen=get_viewport_rect().size;buttons.clear();paint(Rect2(Vector2.ZERO,screen),DARK)
		if ui_mode=="settings":draw_preferences()
		else:draw_title()
		return
	if ui_mode not in ["map","battle"]:
		super._draw()
		if ui_mode=="battle_result":draw_team_poses(minf(580.,footer_y-140.))
		# Keep every existing story and confirmation control. Redraw only the header.
		party_line()
		if ui_mode in ["hearing","forced_warning","forced_confirm","public_hearing","ending","battle_result","mini_choice","guardian_choice","sluice_duel"]:
			for i in party.roster.size():buttons.erase("队员%d"%i)
		paint(Rect2(0,ENTRY,screen.x,87),Color("#11120f"))
		resources(ENTRY+19.)
		paint(Rect2(17,footer_y+30,screen.x-34,27),Color("#1b1713"))
		var prompt:="按物品来源鉴别，证物与私人物件分开保存。" if surface=="town" else "整理物资或查看笔录，返回后继续沿亮处探路。"
		if ui_mode in ["hearing","forced_warning","forced_confirm","public_hearing","ending"]:prompt="听案桌上的选择由你决定。"
		caption(Vector2(25,footer_y+49),prompt,15,FAINT)
		return
	screen=get_viewport_rect().size
	footer_y=screen.y-284.
	buttons.clear()
	paint(Rect2(Vector2.ZERO,screen),Color("#080a09"))
	if ui_mode=="battle":
		encounter_view()
		party_line()
		for i in party.roster.size():buttons.erase("队员%d"%i)
		return
	light_field()
	party_line()
	draw_exploration_controls()

func fit_caption(word:String,width:float,size:int)->String:
	if width<=0:return ""
	if FONT.get_string_size(word,HORIZONTAL_ALIGNMENT_LEFT,-1,size).x<=width:return word
	var t:=word
	while not t.is_empty() and FONT.get_string_size(t+"…",HORIZONTAL_ALIGNMENT_LEFT,-1,size).x>width:t=t.left(t.length()-1)
	return t+"…" if not t.is_empty() else ""

func stone_control(k:String,r:Rect2,direction:bool=false)->void:
	buttons[k]=r
	var pressed:=_press_target==k and _press_context==ui_mode
	paint(r,Color("#211f1b"))
	var seed:=absi(k.hash())
	var tex:=STONE_FACE.get_size()
	var crop:=Rect2(Vector2(float(seed%23),float((seed/23)%23))*tex/192.,tex*.83)
	sprite(STONE_FACE,r.grow(-1.5),Color(.74,.68,.57) if direction else Color(.48,.45,.37),crop)
	paint(r.grow(-1.5),Color(0.,0.,0.,.10 if direction else .21))
	# A shallow, worn recess instead of decorative double-gold borders.
	stroke(r.position+Vector2(1,1),Vector2(r.end.x-1,r.position.y+1),Color("#1a1a15"),2.8)
	stroke(r.position+Vector2(1,1),Vector2(r.position.x+1,r.end.y-1),Color("#1a1a15"),2.8)
	stroke(Vector2(r.position.x+1,r.end.y-1),r.end-Vector2(1,1),Color("#797061"),1.3)
	stroke(Vector2(r.end.x-1,r.position.y+1),r.end-Vector2(1,1),Color("#797061"),1.3)
	if pressed:paint(r.grow(-2.),Color(.02,.02,.015,.28))

func control_tile(k:String,r:Rect2,label:String,detail:String="",icon:String="")->void:
	var dir:=icon in ["上","下","左","右"]
	stone_control(k,r,dir)
	var p:=r.get_center()
	if dir:
		var d:Vector2={"上":Vector2.UP,"下":Vector2.DOWN,"左":Vector2.LEFT,"右":Vector2.RIGHT}[icon]
		var radius:=minf(r.size.x,r.size.y)*.23
		var tip:=p+d*radius;var base:=p-d*radius*.65
		var width:=maxf(4.1,radius*.26)
		for side in [-1,1]:
			var edge:Vector2=base+d.orthogonal()*radius*.92*side
			stroke(tip+Vector2(0,1.2),edge+Vector2(0,1.2),Color("#a4967d"),width+1.0)
			stroke(tip,edge,Color("#2c281f"),width)
		return
	var icon_size:=minf(38.,r.size.y*.43)
	var icon_r:=Rect2(Vector2(p.x-icon_size*.5,r.position.y+3.),Vector2.ONE*icon_size)
	if EXPLORE_ICONS.has(icon):sprite(EXPLORE_ICONS[icon],icon_r,Color(.90,.87,.80))
	var text_size:=mini(19,floori(r.size.y*.23))
	var label_y:=r.position.y+r.size.y*(.62 if not detail.is_empty() else .75)
	center(Vector2(p.x,label_y),fit_caption(label,r.size.x-4.,text_size),text_size,IVORY)
	if not detail.is_empty():
		var dsize:=mini(15,floori(r.size.y*.19))
		center(Vector2(p.x,r.end.y-8.),fit_caption(detail,r.size.x-4.,dsize),dsize,FAINT)

func interaction_verb()->String:
	var t:=cell(player)
	var verbs:={"U":"换气","I":"拓录","L":"拓录","X":"对轨","Y":"对轨","Z":"对轨","J":"探查","S":"返程","V":"转轮","C":"开棺","E":"取证","M":"迎战","B":"应对","D":"应对","A":"查看","K":"查验","O":"查验","P":"辨痕","r":"收取","N":"听门","R":"查看","F":"查验","Q":"查验"}
	var where:={
		"T01":{"A":"换气","F":"登浮棺","R":"锁止回板","C":"行囊" if coffin_open else "开棺"},
		"T01_REVISIT":{"A":"泄压","F":"辨遗物","V":"辨遗物","R":"拉红篓"},
		"T02":{"V":"转轮","Q":"卸配重"},
		"T03":{"V":"移暖盘","F":"通风","Q":"分暖路"},
		"T04":{"V":"移灯罩"},
		"T05":{"V":"托行李","F":"稳内桥","R":"调索"},
		"T06":{"V":"拆工牌","F":"开石门","R":"退拍尺","J":"听案"},
		"T07":{"V":"转轮","F":"排水","R":"松缆","Q":"查舵轴"},
		"T08":{"V":"调潮","F":"置盐盏","R":"置铜鱼","Q":"置灯盏"},
		"T09":{"A":"查看换气","V":"开气阀","R":"扣引线","F":"充气","Q":"松缚扣"},
		"T10":{"A":"查看换气","V":"解双簿扣","R":"抄界牌","F":"抄公簿","Q":"校界牌"},
		"T11":{"L":"救援","N":"听门","V":"对九门","Q":"查横木"},
		"T12":{"A":"查看换气","R":"解压绳","V":"调配重","F":"落桥","X":"分压力环","Y":"分压力环","Z":"分压力环"}
	}
	return str(where.get(region_id,{}).get(t,verbs.get(t,"探查")))

func draw_exploration_controls()->void:
	var y:=footer_y
	paint(Rect2(0,y,screen.x,screen.y-y),Color("#161613"))
	# Shared resource strip, stable fractional widths even on a narrow viewport.
	var left:=screen.x*.48
	var r:=Rect2(7,y+3,screen.x-14,41)
	sprite(STONE_FACE,r,Color(.56,.50,.42));paint(r,Color(.04,.045,.035,.26))
	stroke(r.position+Vector2(1,1),Vector2(r.end.x-1,r.position.y+1),Color("#5f584a"),1.)
	var item_w:=left/3.
	for i in range(3):
		var id:String=["oil","bandage","scrap"][i]
		var cx:=11.+i*item_w
		var iz:=minf(29.,item_w*.4)
		sprite(item_images[id],Rect2(cx,y+8,iz,iz),Color(.88,.86,.81))
		var n:int=party.lamp if id=="oil" else int(party.inventory.get(id,0))
		caption(Vector2(cx+iz+3,y+29),str(n),mini(18,floori(item_w*.25)),RUST if id=="oil" and return_known and party.lamp<=return_cost+3 else IVORY)
	var hx:=left+8.
	var hsize:=mini(17,floori(screen.x*.034))
	caption(Vector2(hx,y+29),"饱食度",hsize,IVORY)
	var bx:=hx+hsize*3+9;var bw:=screen.x-bx-14.
	bar(bx,y+12,bw,20,party.satiety/100.,Color("#59664b") if party.satiety>25 else RUST)
	center(Vector2(bx+bw/2.,y+28),str(party.satiety),16,IVORY)
	# The verb belongs to the current grid only. Move the old interaction target here,
	# leaving both sides of the up arrow completely empty.
	var aw:=clampf(screen.x*.25,104.,144.)
	var action_r:=Rect2(screen.x-aw-7.,y+46,aw,66)
	paint(Rect2(7,y+46,screen.x-14,66),Color("#1b1915"))
	stone_control("交互",action_r)
	var verb:=interaction_verb()
	center(Vector2(action_r.get_center().x,y+86),fit_caption("◆ "+verb,aw-12.,18),18,IVORY)
	var text_w:=action_r.position.x-20.
	caption(Vector2(13,y+70),fit_caption(message,text_w,15),15,IVORY)
	var note:="气量%d · "%oxygen if south_regions.deep(region_id) or region_id in ["T01","T07","T08"] else ""
	note+=party.last_notice if not party.last_notice.is_empty() else "分粮余%d步"%(10-party.steps%10)
	if party.roster.size()>=3:note+=" · 回程%d步"%return_cost if return_known else " · 回程查地图"
	if not return_warning.is_empty():note+=" · "+return_warning
	caption(Vector2(13,y+91),fit_caption(note,text_w,13),13,RUST if oxygen<25 or not return_warning.is_empty() else FAINT)
	var gap:=4.;var margin:=7.;var w:=(screen.x-margin*2.-gap*4.)/5.
	var h:=(screen.y-(y+115.)-6.-gap)/2.
	var tile:=func(col:int,row:int)->Rect2:return Rect2(margin+col*(w+gap),y+115.+row*(h+gap),w,h)
	var progress_key:=region_id+":"+str(visited.size())+":"+str(region_mech.get("position",0))
	if progress_key!=progress_cache_key:
		progress_cache_key=progress_key
		var count:=0
		for c in visited:
			if cell(c)!="#":count+=1
		var total:=0
		for row in map_rows():
			for ch in row:
				if ch!="#":total+=1
		progress_percent=clampi(roundi(100.*count/maxi(1,total)),0,100)
	control_tile("行囊",tile.call(0,0),"背包","%d/%d"%[party.weight(),party.capacity()],"bag")
	control_tile("舆图",tile.call(0,1),"地图","%d%%"%progress_percent,"map")
	control_tile("快捷吃粮",tile.call(4,0),"吃干粮",str(food),"food")
	control_tile("日志",tile.call(4,1),"备忘录","","log")
	# Two negative-space recesses intentionally have no hit targets.
	for col in [1,3]:
		var blank:Rect2=tile.call(col,0)
		paint(blank,Color("#10110e"))
	control_tile("方向:上",tile.call(2,0),"","","上")
	control_tile("方向:左",tile.call(1,1),"","","左")
	control_tile("方向:下",tile.call(2,1),"","","下")
	control_tile("方向:右",tile.call(3,1),"","","右")

func draw_title()->void:
	var s:=screen
	var w:=minf(s.x,s.y*.67)
	sprite(COVER,Rect2((s.x-w)*.5,s.y*.17,w,w),Color(.9,.85,.78))
	for i in range(56):
		var a:=1.-i/56.
		paint(Rect2(0,s.y*.17+i,s.x,1.2),Color(.03,.025,.02,a))
	var title:="盗墓笔录"
	var tw:=TITLE_FONT.get_string_size(title,HORIZONTAL_ALIGNMENT_LEFT,-1,60).x
	draw_string(TITLE_FONT,Vector2((s.x-tw)*.5,s.y*.125),title,HORIZONTAL_ALIGNMENT_LEFT,-1,60,GOLD)
	center(Vector2(s.x*.5,s.y*.181),"第 十 三 声",26,IVORY)
	if ui_mode=="new_confirm":
		paint(Rect2(25,s.y*.64,s.x-50,202),Color("#17120e"))
		center(Vector2(s.x*.5,s.y*.69),"新档会先保留上一份存档",21,GOLD)
		keycap("确认新档",Rect2(50,s.y*.725,s.x-100,56),"确认新档",true)
		keycap("返回",Rect2(50,s.y*.80,s.x-100,56),"取消")
	else:
		if has_save:keycap("继续",Rect2(75,s.y*.70,s.x-150,56),"继 续 探 索",true)
		keycap("新旅程",Rect2(75,s.y*.78,s.x-150,56),"开 始 新 旅 程")
		keycap("设置",Rect2(75,s.y*.86,s.x-150,48),"设 置")
		center(Vector2(s.x*.5,s.y-20),"原创离线探墓 · 提灯版",16,FAINT)
func draw_preferences()->void:
	var r:=Rect2(24,screen.y*.15,screen.x-48,screen.y*.68)
	sprite(PANEL_ART,r,Color(.62,.54,.45))
	center(Vector2(screen.x*.5,r.position.y+45),"探墓设置",27,GOLD)
	var x:=r.position.x+24;var y:=r.position.y+90;var w:=r.size.x-48
	caption(Vector2(x,y),"音效："+("开启" if prefs.enabled else "关闭")+" · 音量%d%%"%prefs.volume,21,IVORY)
	keycap("声音开关",Rect2(x,y+24,w,50),"声音开关")
	keycap("音量减",Rect2(x,y+87,w*.48,50),"音量 −")
	keycap("音量加",Rect2(x+w*.52,y+87,w*.48,50),"音量 +")
	caption(Vector2(x,y+179),"画质："+["低（30帧）","中（45帧）","高（60帧）"][prefs.quality],21,GOLD)
	for i in range(3):keycap(["低画质","中画质","高画质"][i],Rect2(x+i*w/3,y+196,w/3-5,50),["低","中","高"][i],prefs.quality==i)
	caption(Vector2(x,y+270),"只调整光影与帧率，不改变玩法。",17,IVORY)
	keycap("返回",Rect2(x,y+285,w,50),"返回")
	if preference_return not in ["title","battle","sluice_duel"]:keycap("返回标题",Rect2(x,y+347,w,50),"保存并回到标题")

func btn(k:String,r:Rect2,label: String="")->void:
	keycap(k,r,label,k in ["下墓","渡口","返镇","出发"])

func encounter_view()->void:
	var sw:=screen.x
	var b:=screen.y-272.
	var hero:String=battle.actor()
	var n:int=battle.enemies.size()
	if n<1 or not party.PEOPLE.has(hero):return
	var w:float=sw/n
	var high:=b-ENTRY-56.
	for i in n:
		var unit:Dictionary=battle.enemies[i]
		var pic:Texture2D=BOSS if unit.id=="pole" else battle_art[unit.id]
		var attacking:bool=enemy_anim_clock>0. and enemy_active.get(i,"")=="impact"
		var attack_phase:=1.-enemy_anim_clock/.72
		if attacking and attack_phase>.18 and attack_phase<.82 and enemy_attack_art.has(unit.id):pic=enemy_attack_art[unit.id]
		var selected:bool=battle.target==i
		var alive:bool=unit.hp>0
		var bounds:=Rect2(w*i,ENTRY+56,w,high)
		var portion:=minf(high,w*pic.get_height()/float(pic.get_width()))
		var source:=pic.get_size()
		var band:=source.x*portion/w
		var dest:=Rect2(w*i,ENTRY+56+(high-portion)*.5,w,portion)
		var hit:bool=selected and battle_effect>0.0 and battle.last_damage>0
		if hit:
			dest.position.y-=7.*sin(PI*clampf(battle_effect/.44,0.,1.))
		if attacking:
			var lunge:=sin(PI*clampf(attack_phase,0.,1.))
			var grow:=minf(20.,dest.size.x*.065)*lunge
			dest=dest.grow(grow);dest.position.y+=10.*lunge
		sprite(pic,dest,Color.WHITE if alive else Color("#555555"),Rect2(0,(source.y-band)*.21,source.x,band))
		if n>1:paint(bounds.grow(-2),GOLD if selected else STONE,2.)
		paint(Rect2(w*i,b-50,w,50),Color("#100e0bea"))
		caption(Vector2(w*i+11,ENTRY+28),battle.enemy_name(i)+"  "+str(unit.hp)+"/"+str(unit.max),16 if n>1 else 19,IVORY)
		bar(w*i+11,ENTRY+36,w-22,10,unit.hp/float(unit.max),Color("#ac4836"))
		var intent_size:=16 if n>1 else 19
		caption(Vector2(w*i+11,b-27),fit_caption(battle.intent(i) if alive else "已停机",w-22.,intent_size),intent_size,RUST)
		var target_size:=14 if n>1 else 16
		caption(Vector2(w*i+11,b-8),fit_caption(battle.target_hint(i),w-22.,target_size),target_size,IVORY)
		if hit:
			center(Vector2(bounds.get_center().x,b-120),"-"+str(battle.last_damage),31,IVORY)
			var alpha:=clampf(battle_effect/.44,0.,1.)
			stroke(dest.position+Vector2(dest.size.x*.24,dest.size.y*.70),dest.position+Vector2(dest.size.x*.72,dest.size.y*.29),Color(1.,.70,.38,alpha),3.)
		if attacking and attack_phase>.42 and attack_phase<.75:
			glow(Vector2(bounds.get_center().x,b-50),100.,Color(.88,.38,.18,.16))
		buttons["目标:%d"%i]=bounds
	draw_team_poses(b-58.)
	if skill_clock>0.:
		var fx_col:Color={"luo_xun":Color(.58,.82,.77,.55),"shen":Color(1.,.65,.30,.45),"qiao":Color(.55,.77,.68,.45),"wen":Color(.95,.95,.82,.60),"sang":Color(.50,.70,.35,.40)}.get(last_skill,Color.WHITE)
		var fx_p:=Vector2(screen.x*.5,b-105.)
		glow(fx_p,100.+120.*(1.-skill_clock/.50),fx_col)
		for j in range(8):
			var angle:=float(j)*TAU/8.
			var v:=Vector2.from_angle(angle)*(18.+60.*(1.-skill_clock/.50))
			stroke(fx_p+v,fx_p+v*1.2,fx_col,1.6)
	if battle.encounter_id=="imperial_guard":
		caption(Vector2(screen.x-148.,b+32),"帝陵第%d段"%battle.phase_value,16,RUST)
	caption(Vector2(21,b+32),"第 %d 轮    %s行动    气力 %d/3"%[battle.round_no,party.PEOPLE[hero].name,battle.energy.get(hero,0)],20,GOLD)
	caption(Vector2(21,b+64),message if message.length()<=27 else message.left(26)+"…",17,IVORY)
	var slot:float=(sw-30.)/2.
	for i in 4:
		var key:String=["attack","guard","charge","skill"][i]
		var title:String=["攻击","防御","蓄力",battle.special_name(hero)+" · 2气"][i]
		keycap("战斗:"+key,Rect2(17+(i%2)*slot,b+80+floor(i/2.)*65,slot-6,57),title,i==3 and battle.can_act("skill"))
	keycap("战斗:flee",Rect2(17,screen.y-61,sw-38,52),"撤离")

func paint(r:Rect2,c:Color,width:= -1.0)->void:
	draw_rect(r,c,width<0.0,width)

func stroke(a:Vector2,b:Vector2,c:Color,w:=1.0)->void:
	draw_line(a,b,c,w,true)

func dot(p:Vector2,r:float,c:Color,width:= -1.0)->void:
	draw_circle(p,r,c,width<0.0,width,true)

func sprite(pic:Texture2D,r:Rect2,col:=Color.WHITE,source:=Rect2())->void:
	if source.size.x==0:
		source.size=pic.get_size()
	draw_texture_rect_region(pic,r,source,col)

func caption(p:Vector2,word:String,size:=18,col:=IVORY)->void:
	draw_string(FONT,p.round(),word,HORIZONTAL_ALIGNMENT_LEFT,-1,size,col)

func center(p:Vector2,word:String,size:=18,col:=IVORY)->void:
	var span:=FONT.get_string_size(word,HORIZONTAL_ALIGNMENT_LEFT,-1,size).x
	caption(p-Vector2(span*.5,0.),word,size,col)

func rule(y:float,x:float,right:float,col:=Color("#685739"))->void:
	stroke(Vector2(x,y),Vector2(right,y),col)

func di(p:Vector2,w:float,col:Color)->void:
	var points:=[Vector2.UP,Vector2.RIGHT,Vector2.DOWN,Vector2.LEFT,Vector2.UP]
	for i in range(4):stroke(p+points[i]*w,p+points[i+1]*w,col,1.35)

func trim(r:Rect2,strong:=false)->void:
	var col:=Color("#a88c57") if strong else Color("#665337")
	paint(r,Color("#352817") if strong else Color("#201f1a"))
	paint(r.grow(-.7),col,1.15)
	paint(r.grow(-4.),Color("#655238") if strong else Color("#393327"),.8)
	for j in [Vector2(-1,-1),Vector2(-1,1),Vector2(1,-1),Vector2(1,1)]:
		var a:Vector2=r.get_center()+j*(r.size*.5-Vector2.ONE*2)
		stroke(a,a-Vector2(j.x*7,0),GOLD if strong else col,1.2)
		stroke(a,a-Vector2(0,j.y*7),GOLD if strong else col,1.2)

func keycap(k:String,r:Rect2,desc:="",strong:=false)->void:
	var wording:=desc if desc!="" else k
	buttons[k]=r
	trim(r,strong)
	sprite(PANEL_ART,r.grow(-5.),Color(1.,.92,.70,.22),Rect2(90,90,420,420))
	var size:=20 if wording.length()<7 else 17
	if wording.length()*size>r.size.x-10.:size=16
	center(r.get_center()+Vector2(0,size*.34),wording,size,Color("#f6d796") if strong else IVORY)

func bar(x:float,y:float,w:float,h:float,f:float,col:Color)->void:
	paint(Rect2(x,y,w,h),Color("#0b0b0b"))
	paint(Rect2(x+1,y+1,maxf(0.,(w-2.)*clampf(f,0.,1.)),h-2),col)
	if f>0:rule(y+1,x+1,x+maxf(1.,(w-2.)*clampf(f,0.,1.)),col.lightened(.24))

func face(id:String,r:Rect2)->void:
	var pic:Texture2D=portraits[0] if id=="shen" else (portraits[1] if id=="qiao" else extra_portraits.get(id,portraits[0]))
	paint(r,Color("#372e23"))
	var source:=Rect2(Vector2.ZERO,pic.get_size())
	if id in ["shen","qiao"]:source=Rect2(78,0,307,307)
	sprite(pic,r,Color("#f4e6cc"),source)
	paint(r,Color("#82704c"),1.2)

func refresh_return_plan()->void:
	if surface!="tomb":return_cost=0;return_warning="";return_known=false;_return_stamp="";return
	var stamp:=str([region_id,player,gate_open,platform_ready,back_level,trap_seen,hash(region_mech),hash(resolved),visited.size(),oxygen<=24])
	if stamp!=_return_stamp:
		_return_stamp=stamp;_return_route=return_route()
		return_cost=_return_route.size();return_known=return_cost>0 or player==entry_point()
		_return_budget_stamp=""
	var budget_stamp:=str([party.lamp,party.inventory.oil,party.inventory.food,party.steps,party.roster.size(),oxygen])
	if budget_stamp==_return_budget_stamp:return
	_return_budget_stamp=budget_stamp
	return_warning=""
	if not return_known:return
	var budget:=travel_forecast(_return_route)
	if budget.light_short:return_warning="回程缺灯%d"%maxi(1,int(budget.distance)-int(budget.lamp))
	elif budget.gas_short:return_warning="回程缺气"
	elif budget.food_short:return_warning="回程缺粮%d"%maxi(1,int(budget.food_need)-int(party.inventory.food))
	elif budget.need_refill:return_warning="回程需添油"
	elif budget.hazards>0:return_warning="回程有险"

func party_line()->void:
	refresh_return_plan()
	var wide:=screen.x
	paint(Rect2(0,0,wide,ENTRY),Color("#141512"))
	sprite(tile_images[4],Rect2(0,0,wide,ENTRY),Color(.6,.51,.39,.16))
	di(Vector2(24,25),8,GOLD)
	dot(Vector2(24,25),2.3,GOLD)
	var place:String="白芦镇" if surface=="town" else ("沉灯浦" if region_id=="T01" else regions.DESC[region_id].name.split(" · ")[0].left(4))
	var label_limit:=wide-164.
	var place_size:=mini(21,floori(wide*.04))
	var place_fit:=fit_caption(place,label_limit*.51,place_size)
	caption(Vector2(44,34),place_fit,place_size,IVORY)
	var where_x:=44.+FONT.get_string_size(place_fit,HORIZONTAL_ALIGNMENT_LEFT,-1,place_size).x+14.
	caption(Vector2(where_x,32),fit_caption("／ "+location(),wide-130.-where_x,17),17,FAINT)
	var sound:=Rect2(wide-72,0,72,51)
	var sr:=Rect2(wide-122,4,45,43)
	keycap("设置",sr,"设")
	buttons["声音"]=sound
	var start:=Vector2(wide-47,24)
	stroke(start+Vector2(-5,-4),start+Vector2(-5,4),GOLD,3.)
	for j in [-1,1]:
		stroke(start+Vector2(-4,4*j),start+Vector2(4,10*j),GOLD,1.8)
	stroke(start+Vector2(4,-10),start+Vector2(4,10),GOLD,1.8)
	if amb_on:
		for j in [0,1]:
			stroke(start+Vector2(10+6*j,-4-4*j),start+Vector2(12+7*j,0),GOLD,1.6)
			stroke(start+Vector2(10+6*j,4+4*j),start+Vector2(12+7*j,0),GOLD,1.6)
	else:stroke(start+Vector2(-9,12),start+Vector2(17,-12),RUST,2.)
	var n:=party.roster.size()
	var slot:=minf(132.,(wide-32.)/n)
	for i in range(n):
		var id:String=party.roster[i]
		var p:Dictionary=party.PEOPLE[id]
		var m:Dictionary=party.members[id]
		var x:=16.+i*slot
		var area:=Rect2(x,54,slot-5.,82)
		buttons["队员%d"%i]=area
		var active:bool=battle.actor()==id if ui_mode=="battle" else party.active_index==i
		if active:paint(area,Color("#312c22"))
		var face_size:=minf(58.,slot*.45)
		var fr:=Rect2(x+3,57,face_size,face_size)
		face(id,fr)
		if active:paint(fr.grow(2.),GOLD,1.)
		var bx:=fr.end.x+6.
		var name_size:=mini(18,floori((area.end.x-bx)/maxi(1,str(p.name).length())))
		name_size=maxi(12,name_size)
		caption(Vector2(bx,79),fit_caption(p.name,area.end.x-bx-2.,name_size),name_size,GOLD if active else IVORY)
		caption(Vector2(bx,104),str(m.hp),mini(17,floori((area.end.x-bx)/maxi(1,str(m.hp).length()))),RUST if m.hp<p.max_hp*.4 else IVORY)
		if m.wound>0:dot(fr.position+Vector2(face_size-5,7),4.4,RUST)
		bar(x+2,118,slot-12,7,m.hp/float(p.max_hp),Color("#aa4837"))
		bar(x+2,127,slot-12,5,m.stamina/float(p.max_stamina),Color("#819482"))
	if n<3:
		rule(92,slot*n+32,wide-21,Color("#544631"))
		caption(Vector2(slot*n+37,81),"同行  %d 人"%n if surface=="town" else ("回程  %d 步"%return_cost if return_known else "回程  查舆图"),17,RUST if not return_warning.is_empty() and surface!="town" else FAINT)
		caption(Vector2(slot*n+37,117),fit_caption("银元  %d"%party.silver if surface=="town" else (return_warning if not return_warning.is_empty() else "分粮  余 %d 步"%(10-party.steps%10)),wide-slot*n-48.,16),16,RUST if not return_warning.is_empty() and surface!="town" else FAINT)
	rule(ENTRY-1.,0,wide)

func resources(y:float)->void:
	paint(Rect2(0,y,screen.x,49),Color("#191813"))
	rule(y,0,screen.x)
	sprite(item_images.oil,Rect2(13,y+4,36,39))
	caption(Vector2(54,y+30),"灯油 %d"%lamp,18,RUST if lamp<=return_cost+5 else GOLD)
	caption(Vector2(160,y+30),"干粮 %d"%food,18,RUST if food<party.roster.size() else IVORY)
	caption(Vector2(274,y+30),"负重 %d/%d"%[party.weight(),party.capacity()],17,IVORY)
	caption(Vector2(screen.x-105,y+30),"气量 %d"%oxygen if region_id in ["T01","T07","T08","T09","T10","T12"] and ui_mode=="map" else "银元 %d"%party.silver,17,FAINT)
	rule(y+48,0,screen.x,Color("#453928"))

func glow(p:Vector2,d:float,c:Color)->void:
	sprite(_beam,Rect2(p-Vector2.ONE*d*.5,Vector2.ONE*d),c)

func light_field()->void:
	map_rect=Rect2(0,ENTRY,screen.x,footer_y-ENTRY)
	var at_entry:=maxf(0.,1.-absf(player.y-entry_point().y)/4.)
	canvas_center=Vector2(screen.x*.5,ENTRY+map_rect.size.y*.52+minf(42.,map_rect.size.y*.08)*at_entry)
	var v:=foot_delay/ACTION_TIME
	var bounce:=sin(v*PI)
	anchor=canvas_center+Vector2(last_facing)*SIDE*(v*v*(3.-2.*v))
	var home_light:=lamp>0
	var tags:=[]
	var candidates:Array[Vector2i]=layout_helper.candidates(player,anchor,map_rect,SIDE,map_width(),map_height())
	draw_stats.visible_candidates=candidates.size();draw_stats.map_draws+=1
	var pending_key:=region_id+":"+str(player)+":"+str(gate_open)+":"+str(platform_ready)+":"+str(hash(region_mech))
	if pending_key!=_sight_key:_sight_key=pending_key;_sight_cache.clear()
	for c in candidates:
		if not visited.has(c):continue
		var d:Vector2=Vector2(c-player)
		var cp:=anchor+d*SIDE
		if not map_rect.grow(SIDE*.5).has_point(cp):continue
		var r:=Rect2(cp-Vector2.ONE*SIDE*.5,Vector2.ONE*(SIDE+.4))
		var code:=cell(c)
		if code in ["h","H"] and not accessible(c):code="#"
		if region_id=="T12" and code=="J" and not accessible(c):code="#"
		var dist:float=cp.distance_to(canvas_center)/SIDE
		if not _sight_cache.has(c):_sight_cache[c]=line_visible(c)
		var light:bool=bool(_sight_cache[c]) and dist<=4.3
		var facing:=Vector2(last_facing)
		var ahead:=maxf(0.,facing.dot(d.normalized()))
		var reach:=3.65 if home_light else 1.35
		var lum:=clampf(1.14-dist/(reach+ahead*.96),.14,1.04) if light else .16
		var tint:=Color(1.,.87,.69).lerp(Color(.49,.62,.66),clampf((dist-1.)*.3,0.,1.))
		if code=="#":lum*=.82
		var mod:=Color(tint.r*lum,tint.g*lum,tint.b*lum)
		var idx:int=posmod(c.x*31+c.y*47+(c.x*c.y*17)%13,4)
		if code=="#":idx=4+idx
		elif flood(c):
			idx=8 if c.x%3!=0 else 9
			mod=Color(.82*lum,1.12*lum,1.14*lum)
		elif code=="T" and not trap_seen:idx=10
		elif (code=="G" and not gate_open) or code=="B":idx=11
		if region_id!="T01":mod*=regions.DESC[region_id].get("theme",Color.WHITE)
		var terrain:Texture2D=tile_images[idx]
		if region_id in ["T07","T08"] and not flood(c) and idx<=7:terrain=south_tiles[(4 if region_id=="T08" else 0)+(2 if code=="#" else 0)+posmod(c.x+c.y,2)]
		if region_id=="T09":terrain=south_tiles[(10 if code=="#" else 8)+posmod(c.x+c.y,2)]
		if region_id=="T10":terrain=south_tiles[(10 if code=="#" else 4)+posmod(c.x+c.y,2)]
		if region_id=="T11" and idx<=7:terrain=south_tiles[(14 if code=="#" else 12)+posmod(c.x+c.y,2)]
		if region_id=="T11" and code in ["N","H"]:terrain=south_tiles[14]
		if region_id=="T12":terrain=south_tiles[(18 if code=="#" else 16)+posmod(c.x+c.y,2)]
		if region_id=="T02" and (idx<=7):terrain=biome_textures[idx]
		if region_id=="T03":
			if idx<=7:terrain=biome_textures[idx+8]
			elif code=="~":terrain=biome_textures[11]
		elif region_id in ["T04","T05","T06","T01_REVISIT"] and idx<=7:
			var base:int={"T04":16,"T05":20,"T06":24,"T01_REVISIT":28}[region_id]
			terrain=biome_textures[base+(2 if code=="#" else 0)+posmod(c.x+c.y,2)]
		# Use offset crops of existing wood planks for the ship; no fake reveal or new geology.
		if region_id=="T07" and code!="#" and not flood(c) and idx<=7:
			var ts:=terrain.get_size();var shift:=Vector2(posmod(c.x*17+c.y*11,25),posmod(c.x*7+c.y*23,25))
			sprite(terrain,r,mod,Rect2(shift,ts-Vector2(26,26)))
		else:sprite(terrain,r,mod)
		if code=="#":
			paint(r,Color(0,0,0,.16))
			for dir in [Vector2i.RIGHT,Vector2i.DOWN,Vector2i.LEFT,Vector2i.UP]:
				if visited.has(c+dir) and cell(c+dir)!="#":
					var edge:=cp+Vector2(dir)*SIDE*.49
					var across:=Vector2(dir).orthogonal()*SIDE*.49
					stroke(edge-across,edge+across,Color(.64,.56,.42,.55*lum),3.)
					stroke(edge+Vector2(dir)*4-across,edge+Vector2(dir)*4+across,Color(0,0,0,.70),7.)
					stroke(edge+Vector2(dir)*9-across,edge+Vector2(dir)*9+across,Color(0,0,0,.26),4.)
			continue
		paint(r,Color(.015,.02,.015,.58),1.3)
		if flood(c) and light:
			var wave:=sin(elapsed*2.5+c.x*1.7+c.y)
			stroke(cp+Vector2(-21,9+wave*2),cp+Vector2(5+wave*4,9+wave*2),Color(.65,.87,.88,.23*lum),1.4)
			stroke(cp+Vector2(-12,13-wave*2),cp+Vector2(8,13-wave*2),Color(.68,.87,.9,.28*lum))

		var tone:=Color(.33,.34,.32).lerp(Color.WHITE,lum)
		var tags_for:={"N":"户","H":"门","U":"气","P":"痕","h":"隐","w":"栅","r":"藏","t":"险","I":"令","L":"榜","J":"案","X":"工","Y":"缆","Z":"簧","V":"轮","B":"守","C":"棺","E":"证","S":"渡","R":"机","K":"轴","O":"物","D":"镇","A":"查","F":"查","Q":"查","M":"敌"}
		if region_id=="T12" and code=="J":tags_for["J"]="桥"
		if region_id=="T11" and code=="L":tags_for["L"]="援"
		if code=="E" and (evidence if region_id=="T01" else region_mech.get("e",false)):
			tags_for.erase(code)
		if code=="K" and world_flags.get("K01" if region_id=="T01" else regions.DESC[region_id].get("k",""),false):
			tags_for.erase(code)
		if code=="O" and relics.has("O01" if region_id=="T01" else regions.DESC[region_id].get("o","")):
			tags_for.erase(code)
		if code in ["B","D","M"]:
			var enemy:String=regions.enemy(region_id,code)
			if not resolved.get(enemy,false) and battle_art.has(enemy):
				sprite(battle_art[enemy],r.grow(-5.),tone)
			else:tags_for.erase(code)
		elif code in tags_for:
			if code=="O":
				var rid:String="O01" if region_id=="T01" else str(regions.DESC[region_id].get("o",""))
				if item_images.has(rid) and not relics.has(rid):sprite(item_images[rid],r.grow(-7.),tone)
			var objects:={"N":11,"H":11,"U":15,"P":10,"h":11,"w":11,"r":14,"t":10,"I":10,"L":10,"J":10,"X":10,"Y":10,"Z":10,"V":13,"C":12,"E":14,"S":15,"R":13,"K":11,"O":14,"A":15,"F":12,"Q":11}
			if c!=player and code!="O":sprite(tile_images[objects[code]],r.grow(-6.),tone)
		# A nearby physical trace, not an all-map spoiler: worn amber-red
		# indication of a visible risk the player can choose to approach.
		if light and lum>.28 and (c-player).length()<=1.5 and not route_hazard(c).is_empty():
			var edge:=r.grow(-5.)
			stroke(Vector2(edge.position.x+3,edge.end.y-2),Vector2(edge.end.x-3,edge.end.y-2),Color(.74,.37,.23,.70*lum),2.5)
		if tags_for.has(code) and lum>.26 and (c==player or (c-player).length()<=1.1 or code=="S"):
			tags.append([cp+Vector2(-20,-20),tags_for[code]])
		if path.has(c):dot(cp,3.2,GOLD)
	if home_light:
		var live:=1. if prefs.quality==0 else .98+.04*sin(elapsed*3.2)+.02*sin(elapsed*7.5)
		glow(canvas_center+Vector2(last_facing)*71,352,Color(.99,.66,.24,.23*live))
		glow(canvas_center+Vector2(15,-16),201,Color(.99,.54,.1,.46*live))
		if prefs.quality==2:
			for i in range(9):
				dot(canvas_center+Vector2(sin(elapsed*.22+i*3.)*98.,cos(elapsed*.16+i*7.)*84.),1.1,Color(.8,.61,.31,.24))
	# Markers go on the last pass so the tile directly above cannot cover a label.
	for info in tags:
		var loc:Vector2=info[0]
		paint(Rect2(loc.x-12,loc.y-12,24,24),Color("#15150ff2"))
		center(loc+Vector2(0,6),info[1],16,GOLD)
	dot(canvas_center+Vector2(0,14),24,Color(0,0,0,.45))
	var pos:=canvas_center+Vector2(0,-3-bounce*4.)
	var walking_size:=80.+(1.1*sin(elapsed*1.7) if motion.stride<=0. else 0.)
	motion.direction=last_facing
	sprite(motion.WALK,Rect2(pos-Vector2.ONE*walking_size*.5,Vector2.ONE*walking_size),Color.WHITE if home_light else Color("#636570"),motion.walk_rect())
	if home_light:glow(pos+Vector2(14,-18),49.,Color(1.,.78,.29,.60))
	var dir:=Vector2(last_facing)
	var arrow:=canvas_center+dir*47.
	for s in [-1.,1.]:stroke(arrow,arrow-dir*5+dir.orthogonal()*6*s,GOLD,2.2)

	paint(Rect2(0,ENTRY,245,40),Color("#10110fef"))
	di(Vector2(20,ENTRY+20),5.,GOLD)
	var badge:="前池 %d   后池 %d"%[front_level,back_level] if region_id=="T01" else str(regions.DESC[region_id].get("mechanic","探路"))
	if region_id=="T12":badge="压力环 %d/3"%region_mech.get("rings",{}).size()
	if region_id=="T11":badge="九门辨声 %d/9"%south_regions.door_total(region_mech)
	if region_id=="T10":badge="双街 %d/2"%((1 if region_mech.clues.get("R",false) else 0)+(1 if region_mech.clues.get("F",false) else 0))
	if region_id=="T09":badge="潜水 · "+("引线已扣" if region_mech.get("line",false) else "尚未扣线")
	if region_id=="T08":badge=["退潮","涨潮","满潮"][clampi(int(region_mech.position),0,2)]+" · 供盏%d/3"%region_mech.get("offerings",[]).size()
	if region_id=="T07":badge=["右倾","配平","左倾"][clampi(int(region_mech.position),0,2)]+(" · 已排水" if region_mech.vent else " · 积水")
	caption(Vector2(37,ENTRY+27),badge.left(11),17,GOLD)

```

## `project/main.gd`

```gdscript
extends Node2D

const FONT = preload("res://assets/SC.otf")
const GOLD = Color("#c2ab78")
const IVORY = Color("#d6cbb3")
const STONE = Color("#443d33")
const TILE := 57.0
const W := 15
const H := 17
const MAP := [
"###############",
"###..R..#######",
"###..C..#######",
"###.....#######",
"#####.#########",
"##......#..K..#",
"##..V...G..ED.#",
"##......#..O..#",
"#####.#########",
"###.....#.....#",
"###..T..#..B..#",
"###.....#.....#",
"#####.#####.###",
"###...~F~...###",
"###.M.~~~A..###",
"###....S....###",
"###############"
]
var tile_images: Array[Texture2D] = []
var item_images:Dictionary={}
var portraits: Array[Texture2D] = []
var extra_portraits:Dictionary={}
var player := Vector2i(7,15)
var visited := {}
var gate_open := false
var coffin_open := false
var trap_seen := false
var evidence := false
var world_flags:Dictionary={}
var relics:Dictionary={}
var route_choices:Dictionary={}
var front_level:int=2
var back_level:int=0
var oxygen:int=100
var platform_ready:bool=false
var check_valve:bool=false
var save_path:String="user://remake_slot.json"
var saves := preload("res://save_slot.gd")
var save_result:bool=false
var party := preload("res://party.gd").new()
var battle := preload("res://combat.gd").new()
var shop := preload("res://shop.gd").new()
var hearing := preload("res://endings.gd").new()
var location_art:Dictionary={}
var surface:String="tomb"
var region_id:String="T01"
var regions:=preload("res://regions.gd")
var registry:=preload("res://content_registry.gd")
var extension_records:Dictionary={}
var south:=preload("res://south_story.gd")
var south_regions:=preload("res://south_regions.gd")
var south_end:=preload("res://south_ending.gd")
var south_market:=preload("res://south_market.gd")
var ferry_page:int=0
var recruit_page:int=0
var extensions:=preload("res://tomb_extensions.gd")
var expanded_maps:Dictionary={}
var sluice_duel:=preload("res://sluice_duel.gd").new()
var region_states:Dictionary={}
var region_mech:Dictionary=regions.initial()
var shop_pick:String="bowl"
var shop_page:int=0
var relic_pick:String="O01"
var relic_page:int=0
var detail_text:String=""
var resolved:Dictionary={}
var battle_effect:float=0.0
var battle_log:String=""
var battle_art:Dictionary={}
var battle_reward:int=0
# Compatibility accessors keep map/QA calls backed by a single party state.
var food:int:
	get:return party.inventory.food
	set(v):party.inventory.food=v
var oil_flasks:int:
	get:return party.inventory.oil
	set(v):party.inventory.oil=v
var lamp:int:
	get:return party.lamp
	set(v):party.lamp=v
var hp:Array:
	get:
		var values:=[]
		for id in party.roster:values.append(party.members[id].hp)
		return values
var message := "沉灯浦 · 退潮后的旧水道"
var ui_mode := "map"
var walking := false
var path: Array[Vector2i] = []
var move_clock := 0.0
var last_facing := Vector2i.UP
var elapsed := 0.0
var screen := Vector2(540,960)
var map_rect := Rect2()
var footer_y := 820.0
var buttons: Dictionary = {}
var qa := false
var shade_texture: Texture2D

func _ready() -> void:
	south_regions.install()
	south_market.install()
	for id in party.PEOPLE:party.ensure_member(id)
	for id in party.GOODS:
		if not party.inventory.has(id):party.inventory[id]=0
	for id in party.EQUIPMENT:
		if not party.stock.has(id):party.stock[id]=0
	for id in shop.CATALOG:
		if not shop.goods.has(id):shop.goods[id]={"state":"available","inspected":false}
	for i in range(16):
		tile_images.append(load("res://assets/tiles/t%02d.png" % i))
	portraits = [preload("res://assets/portraits/shen_yan.png"),preload("res://assets/portraits/qiao_wei.png")]
	for id in ["food","oil","bandage","scrap","short_blade","bamboo_pole","cloth_coat","leather_coat","iron_blade","bronze_guard","bowl","jar","bolt","lantern","wood_case","seal_blank","tea_pot","wood_wheel","O01","O02","O03","O04","O05","O06","porcelain"]:
		item_images[id]=load("res://assets/items/"+id+".png")
	for i in range(7,13):item_images["O%02d"%i]=load("res://assets/south/O%02d.jpg"%i)
	extra_portraits={"wen":preload("res://assets/portraits/wen_ling.jpg"),"sang":preload("res://assets/portraits/sang_zhao.jpg")}
	for cat in [party.GOODS,party.EQUIPMENT,shop.CATALOG]:
		for id in cat:
			if not item_images.has(id) and cat[id].has("art"):item_images[id]=load(cat[id].art)
	for id in party.PEOPLE:
		if id not in ["shen","qiao","wen","sang"] and party.PEOPLE[id].has("art"):extra_portraits[id]=load(party.PEOPLE[id].art)
	location_art={"town":preload("res://assets/locations/town.jpg"),"shop":preload("res://assets/locations/shop.jpg"),"supplies":preload("res://assets/locations/supplies.jpg"),"ferry":preload("res://assets/locations/ferry.jpg"),"hearing":preload("res://assets/locations/hearing.jpg"),"imperial":preload("res://assets/locations/imperial.jpg"),"workshop":preload("res://assets/locations/workshop.jpg")}
	battle_art={"m":preload("res://assets/enemies/pole_keeper.jpg"),"pole":preload("res://assets/enemies/pole_keeper.jpg"),"lamp":preload("res://assets/enemies/lamp_mother.jpg"),"lamp_shard":preload("res://assets/enemies/lamp_mother.jpg")}
	for id in battle.SPECS:
		if not battle_art.has(id):battle_art[id]=load(battle.SPECS[id].art)
	var im := Image.create(256,256,false,Image.FORMAT_RGBA8)
	for y in range(256):
		for x in range(256):
			var rr := Vector2(x-127.5,y-127.5).length()/127.5
			im.set_pixel(x,y,Color(.93,.61,.24,clampf(pow(maxf(0.,1.-rr),2.)*.54,0.,.54)))
	shade_texture = ImageTexture.create_from_image(im)
	qa = OS.get_environment("DMB_REMAKE_QA")=="1"
	if not qa:
		if not load_progress():
			surface="town";ui_mode="town";message="白芦镇 · 听瓦斋。雨中响起第十三声。"
	reveal()
	if not qa and surface=="tomb":
		TombAudio.ambience(7 if region_id=="T05" else 6,1.0,-10.0)

func entry_point()->Vector2i:
	if region_id!="T01" and regions.DESC.has(region_id) and regions.DESC[region_id].get("spawn") is Array:
		var a:Array=regions.DESC[region_id].spawn
		if a.size()==2:return Vector2i(int(a[0]),int(a[1]))
	return Vector2i(7,15)
func map_rows()->Array:
	if not expanded_maps.has(region_id):
		var base:Array=MAP if region_id=="T01" else regions.MAPS[region_id]
		expanded_maps[region_id]=extensions.build(region_id,base)
	return expanded_maps[region_id]
func map_width()->int:return map_rows()[0].length()
func map_height()->int:return map_rows().size()
func cell(c:Vector2i) -> String:
	var rows:Array=map_rows()
	if c.x<0 or c.y<0 or c.y>=rows.size() or c.x>=rows[0].length():return "#"
	if region_id=="T02":
		# Middle streets move with the axle; perimeter and V remain reachable.
		var shift:=clampi(int(region_mech.get("position",0)),0,2)
		var blocked_x:int=[3,4,6][shift]
		if c.y==10 and c.x==blocked_x:return "#"
		if c.y==9 and c.x==[6,3,4][shift]:return "T"
	if region_id=="T04" and c.y==10:
		var slot:int=clampi(int(region_mech.get("position",0)),0,2)
		if c.x==[4,8,5][slot]:return "#"
	return south_regions.surface_tile(region_id,rows[c.y].substr(c.x,1),c,region_mech)

func accessible(c:Vector2i) -> bool:
	var t:=cell(c)
	if region_id=="T11" and t=="H" and not south_regions.door_open(c,region_mech):return false
	if region_id=="T12" and t=="J" and not region_mech.get("bridge",false):return false
	if t in ["h","w"] and not extensions.passable(region_id,t,c,region_mech):return false
	if region_id!="T01":
		var d:Dictionary=regions.DESC[region_id]
		return t!="#" and (t!="G" or gate_open) and (t not in ["K","O"] or region_id=="T01_REVISIT" or resolved.get(d.guardian,false))
	return t!="#" and (t!="G" or gate_open) and (t!="F" or back_level>=2) and (t!="R" or platform_ready) and (t!="K" or resolved.get("lamp",false)) and (t!="O" or resolved.get("lamp",false))

func reveal() -> void:
	for y in range(player.y-3,player.y+4):
		for x in range(player.x-3,player.x+4):
			var c := Vector2i(x,y)
			if c.x>=0 and c.x<map_width() and c.y>=0 and c.y<map_height() and Vector2(c-player).length()<=3.0 and line_visible(c):
				visited[c]=true

func line_visible(c:Vector2i)->bool:
	var d := c-player
	var steps := maxi(absi(d.x),absi(d.y))
	for i in range(1,steps):
		var p := Vector2(player)+Vector2(d)*float(i)/steps
		var q := Vector2i(roundi(p.x),roundi(p.y))
		if not accessible(q):
			return false
	return true

# Known danger is never silently chosen as a transit tile when an alternate
# lit route exists. Direct direction keys still express the player's decision.
func route_hazard(c:Vector2i)->String:
	var t:=cell(c)
	if t in ["M","B","D"]:
		var id:String=regions.enemy(region_id,t)
		if not id.is_empty() and not resolved.get(id,false):return "守卫尚未截停"
	if t=="t" and not region_mech.get("branch",{}).get("traps",{}).get(extensions.key(c),false):return "异常地砖"
	if t=="T" and (region_id=="T02" or (region_id=="T01" and not trap_seen)):return "活动石缝"
	if t=="~":
		if region_id=="T03" and not region_mech.get("vent",false):return "瘴气未散"
		if region_id=="T05" and not region_mech.get("vent",false):return "风梁未稳"
		if region_id in ["T01","T07","T08"] and oxygen<=24:return "积水耗气"
	return ""

func find_path(target:Vector2i,safe_only:bool=false,allow_risky_target:bool=false)->Array[Vector2i]:
	var result:Array[Vector2i]=[]
	if not accessible(target) or not visited.has(target):
		return result
	var queue:Array[Vector2i]=[player]
	var parent:Dictionary={player:player}
	while not queue.is_empty():
		var p:Vector2i=queue.pop_front()
		if p==target:
			while p!=player:
				result.push_front(p)
				p=parent[p]
			return result
		for d in [Vector2i.UP,Vector2i.DOWN,Vector2i.LEFT,Vector2i.RIGHT]:
			var n:Vector2i=p+d
			if accessible(n) and visited.has(n) and not parent.has(n):
				if safe_only and not route_hazard(n).is_empty() and not (allow_risky_target and n==target):continue
				parent[n]=p
				queue.append(n)
	return result

# Only route through observed, currently traversable cells; if there is
# no safe through-route, stop just before the first risk instead of marching
# the player across it. A tap on the risky tile itself is explicit.
var path_stop_notice:String=""
func queue_travel(goal:Vector2i)->void:
	path_stop_notice=""
	path.clear()
	if goal==player:
		interact();return
	var direct:=find_path(goal)
	if direct.is_empty():
		message="此路未通，先靠近再探查。";return
	var safe:=find_path(goal,true,true)
	if not safe.is_empty():
		path=safe
		if safe.size()>direct.size():message="已绕开可察觉的危险，需%d步。"%safe.size()
		return
	for c in direct:
		var hazard:=route_hazard(c)
		if c!=goal and not hazard.is_empty():
			path_stop_notice=hazard+"，停步。可用方向键主动前进或绕行。"
			break
		path.append(c)
	if path.is_empty() and not path_stop_notice.is_empty():
		message=path_stop_notice;path_stop_notice=""
	elif not path_stop_notice.is_empty():
		message="先走到险处之前，再由你决定。"

func return_route()->Array[Vector2i]:
	var safe:=find_path(entry_point(),true,false)
	return safe if not safe.is_empty() or player==entry_point() else find_path(entry_point())

# Forecast uses the precise existing step, ration and oxygen rules, no added
# costs, and never consumes an item. Lamp reserves assume sensible refills.
func travel_forecast(route:Array[Vector2i])->Dictionary:
	var distance:=route.size()
	var servings:=int((party.steps+distance)/10)-int(party.steps/10)
	var food_need:=servings*party.roster.size()
	var remaining_gas:=oxygen
	var least_gas:=oxygen
	var gas_exhausted:=false
	var danger:=0
	for c in route:
		var t:=cell(c)
		if not route_hazard(c).is_empty():danger+=1
		if south_regions.deep(region_id):
			if south_regions.deep_air(region_id,t,region_mech):remaining_gas=100
			else:remaining_gas=maxi(0,remaining_gas-maxi(1,south_regions.oxygen_cost(region_id,t,region_mech)-south_market.oxygen_discount(party)))
		elif region_id=="T01":
			if t in ["~","F"]:remaining_gas=maxi(0,remaining_gas-(12 if back_level>=2 else 5))
			else:remaining_gas=mini(100,remaining_gas+22)
		elif region_id in ["T07","T08"]:
			remaining_gas=maxi(0,remaining_gas-8) if t=="~" else mini(100,remaining_gas+15)
		if region_id=="T01" and t=="A":remaining_gas=100
		if remaining_gas==0 and (south_regions.deep(region_id) or (region_id in ["T07","T08"] and t=="~") or (region_id=="T01" and t in ["~","F"])):gas_exhausted=true
		least_gas=mini(least_gas,remaining_gas)
	var light_total:=party.lamp+int(party.inventory.oil)*24
	return {"distance":distance,"lamp":light_total,"need_refill":party.lamp<distance,"light_short":light_total<distance,"food_need":food_need,"food_short":int(party.inventory.food)<food_need,"gas_min":least_gas,"gas_short":gas_exhausted,"hazards":danger}

func save_after_step()->bool:return save_progress()

func step_to(p:Vector2i)->bool:
	if absi(p.x-player.x)+absi(p.y-player.y)!=1 or not accessible(p):
		return false
	if not party.walk(cell(p)=="~" or (south_regions.deep(region_id) and not south_regions.deep_air(region_id,cell(p),region_mech))):
		message="灯油耗尽，补油或使用紧急返营。"
		return false
	last_facing=p-player
	player=p
	var extra:=cell(p)
	if south_regions.deep(region_id):
		if south_regions.deep_air(region_id,extra,region_mech):oxygen=100
		else:
			oxygen=maxi(0,oxygen-maxi(1,south_regions.oxygen_cost(region_id,extra,region_mech)-south_market.oxygen_discount(party)))
			if oxygen<=0:
				for id in party.roster:party.hurt(id,18,true)
				player=entry_point();path.clear();oxygen=100
				message="气量耗尽，队伍沿应急引线被拖回入口，带伤。"
				TombAudio.play_cue(16);reveal();save_after_step();return true
	if extra=="t":
		var b:Dictionary=extensions.branch(region_mech)
		var key:String=extensions.key(p)
		if not b.traps.get(key,false):
			b.traps[key]=true;path.clear()
			if region_id=="T02":
				party.hurt("shen",22,true);TombAudio.play_cue(10);message="失稳配重夹住脚边石板！可沿外缘绕行。"
			elif region_id=="T03":
				party.hurt("shen",19 if region_mech.vent else 30,true);TombAudio.play_cue(14);message="蛇巢旧网惊动毒蛇，退到白穗龛可休整。"
			elif region_id=="T04":
				party.hurt("shen",12,false);TombAudio.play_cue(11);message="假影下藏着裂镜，绕行可避过。"
			elif region_id=="T05":
				party.hurt("shen",18 if region_mech.vent else 30,true);TombAudio.play_cue(15);message="木梁倾斜，抓边止住跌落。"
			elif region_id=="T06":
				party.hurt("shen",27,true);TombAudio.play_cue(15);message="旧落锤压下，按板缝提示绕行。"
			elif region_id=="T01_REVISIT":
				oxygen=maxi(0,oxygen-30);party.hurt("shen",14,true);TombAudio.play_cue(5);message="残流冲过检修槽，撤离水线。"
			else:
				party.hurt("shen",25,true);TombAudio.play_cue(11);message="隐蔽压板落下！可绕开石缝。"
			reveal();save_after_step();return true
	elif extra in ["P","h","w","r"]:
		message={"P":"墙面有不同的刻痕，停步查看。","h":"暗门已显出通道。","w":"退水检修路。","r":"有一处可收取的探索奖励。"}[extra]
		TombAudio.play_cue(4);reveal();save_after_step();return true
	if region_id!="T01":
		var t:=cell(p)
		if south_regions.deep(region_id):
			message="气龛 · 换气完毕。" if south_regions.deep_air(region_id,t,region_mech) else "潜水气量%d · 沿引线找到下个气龛。"%oxygen
			if t in ["M","B","D"]:message=battle.SPECS[regions.enemy(region_id,t)].name+" · 选择应对。"
		elif region_id in ["T07","T08"] and t=="~":
			oxygen=maxi(0,oxygen-8)
			if oxygen==0:party.hurt("shen",4,false)
			message=("倾斜船舱积水，气量%d；配平并启动舱底泵。"%oxygen if region_id=="T07" else "潮池水深，当前气量%d。"%oxygen)
		elif region_id in ["T07","T08"] and t!="~":
			oxygen=mini(100,oxygen+15);message=regions.DESC[region_id].name
			if t in ["A","F","R","V","Q"]:message="发现"+regions.DESC[region_id].mechanic+"相关机关。"
			elif t in ["M","B","D"]:message=battle.SPECS[regions.enemy(region_id,t)].name+" · 靠近后选择应对。"
		elif region_id=="T03" and t=="~" and not region_mech.vent:
			party.hurt("shen",13,true);message="吸入瘴气，先移暖盘并打开低风道。"
			TombAudio.play_cue(14)
		elif region_id=="T05" and t=="~" and not region_mech.vent:
			var falls:int=int(region_mech.get("wind_steps",0))+1
			region_mech["wind_steps"]=falls
			message="松板掉砂，先配重。" if falls==1 else "风梁倾斜，抓边稳住了。"
			if falls>1:party.hurt("shen",17,true)
		elif region_id=="T02" and t=="T":
			message="移动街区留下的石缝，小心通过。";party.hurt("shen",9,false)
		elif t in ["M","B","D"]:
			message=battle.SPECS[regions.enemy(region_id,t)].name+" · 靠近后选择应对。"
		elif t in ["A","F","R","V","Q"]:
			message="发现"+regions.DESC[region_id].mechanic+"相关机关。"
		else:message=regions.DESC[region_id].name
		TombAudio.play_cue(5 if t=="~" or south_regions.deep(region_id) else 4,null,-4.5);reveal();save_after_step();return true
	var wet:bool=cell(p)=="~" or cell(p)=="F"
	if wet:
		oxygen=maxi(0,oxygen-(12 if back_level>=2 else 5))
		if oxygen==0:party.hurt("shen",13,true)
	else:
		oxygen=mini(100,oxygen+22)
	TombAudio.play_cue(5 if wet else 4,null,-4.5)
	reveal()
	if cell(p)=="T" and not trap_seen:
		path.clear()
		trap_seen=true
		party.hurt("shen",22,true)
		TombAudio.play_cue(11)
		message="脚下石板沉落！沈砚受伤。"
	elif cell(p)=="V":
		message="古铜水轮：调低前池水位。"
	elif cell(p)=="C":
		message="旧棺椁：盖上有十二道刻痕。"
	elif cell(p)=="E":
		message="石龛里藏着旧水尺。"
	elif cell(p)=="B":
		message="撑篙翁，探查其顶篙与横扫。"
	elif cell(p)=="D":
		message="十二灯母，一排灯座缓缓亮起。"
	elif cell(p)=="M":
		message="一具残役偶尚未停下。"
	elif cell(p)=="A":
		oxygen=100;message="气龛，暂时换气。"
	elif cell(p)=="F":
		message="水位托起了棺台，可以攀上去。"
	elif cell(p)=="R":
		message="上层止回板，锁定后可调换灯阵。"
	elif cell(p)=="K":
		message="双槽点名轴，试音簧仍然连接。"
	elif cell(p)=="O":
		message="祭台上的缺尾银鳊仍有旧刻痕。"
	elif cell(p)=="S":
		message="入口还在。可以整备后再下墓。"
	save_after_step()
	return true

func interact()->void:
	var code:=cell(player)
	if code=="P":
		message=extensions.clue(region_id,player,region_mech);TombAudio.play_cue(2);reveal();save_progress();queue_redraw();return
	if code=="r":
		message=extensions.loot(region_id,player,region_mech,party);TombAudio.play_cue(3);save_progress();queue_redraw();return
	if region_id!="T01":
		interact_region();save_progress();queue_redraw();return
	var t:=cell(player)
	if t=="V":
		if not gate_open:
			gate_open=true; front_level=0;back_level=2;TombAudio.play_cue(9); reveal()
			message="前池下降，后池升起，东侧石闸开启。"
		else:
			message="水轮已锁定，石闸保持开启。"
		if resolved.get("pole",false) and route_choices.get("pole","")=="battle" and not region_mech.get("sluice_drained",false):
			region_mech["sluice_drained"]=true;TombAudio.play_cue(9);message="将水轮再退一格，硬拆渡偶后排水栅终于疏通。";reveal()
	elif t=="C":
		if not coffin_open:
			coffin_open=true; var gained:=party.add_loot("food",4); party.stored_rice=4-gained; TombAudio.play_cue(8)
			message="收下%d份干粮，余粮与青花罐可在行囊查看。"%gained
		else:
			message="打开行囊，可在棺旁存取干粮和瓷罐。"
	elif t=="E" and not evidence:
		evidence=true; world_flags["E01"]=true; party.evidence["E01"]=true; party.invitations["wen"]=true; TombAudio.play_cue(3); message="收录证据：E01 · 旧水尺。"
	elif t=="F":
		if back_level>=2:
			platform_ready=true;TombAudio.play_cue(8);message="浮棺托起靠梯，上层止回板可以到达。";reveal()
		else:message="后池水位不足，先调水。"
	elif t=="R":
		if platform_ready:
			check_valve=true;TombAudio.play_cue(10);message="止回板锁定，灯阵可安全换池。"
		else:message="先登上浮棺台。"
	elif t=="A":
		oxygen=100
		if not world_flags.get("AIR_CACHE",false):
			var gain:int=party.add_loot("oil",2)
			if gain>0:world_flags["AIR_CACHE"]=true
			message="换气并发现%d瓶检修灯油。"%gain
		else:message="在气龛换气。"
	elif t=="M":
		start_battle("m")
	elif t=="B":
		if not resolved.get("pole",false):
			ui_mode="mini_choice";path.clear();message="渡偶卡在环轨上，选择诱导或战斗。"
		else:message="撑篙翁已停机。"
	elif t=="D":
		if resolved.get("lamp",false):message="灯母已停机。"
		elif not resolved.get("pole",false):message="先处理撑篙翁。"
		else:
			ui_mode="guardian_choice";path.clear();message="十二座女侍灯共用浮筒。"
	elif t=="K":
		if resolved.get("lamp",false) and not world_flags.get("K01",false):
			world_flags["K01"]=true;TombAudio.play_cue(17);TombAudio.play_cue(18)
			message="截断试音支路，收录K01双槽点名轴。"
		else:message="试音支路已经截断，原轴留在湿壁内。"
	elif t=="O":
		if not relics.has("O01"):
			relics["O01"]={"name":"缺尾银鳊","ownership":"二闸工家用","condition":"原痕保留"}
			TombAudio.play_cue(3);message="收录缺尾银鳊，保留原有刻痕。"
		else:message="旧物已记录，不可重复拾取。"
	elif t=="S":
		ui_mode="camp";path.clear()
		if world_flags.get("K01",false):
			if not world_flags.get("RETURNED_T01",false):
				party.silver+=28;world_flags["RETURNED_T01"]=true
			message="携双槽点名轴线索返回，沉灯浦告一段落。"
		else:message="回到营地，补给需要银元。"
	else:
		message="此处无可操作机关。"
	save_progress()
	queue_redraw()

func _process(delta:float)->void:
	elapsed+=delta
	battle_effect=maxf(0.,battle_effect-delta)
	if not path.is_empty() and ui_mode=="map":
		move_clock+=delta
		if move_clock>=0.17:
			move_clock=0.0
			var next:=path.pop_front() as Vector2i
			var danger:=route_hazard(next)
			if not path.is_empty() and not danger.is_empty():
				path.clear();path_stop_notice="";message=danger+"，停在安全格。";save_progress()
			elif not step_to(next):
				path.clear();path_stop_notice="";save_progress()
			elif path.is_empty() and not path_stop_notice.is_empty():
				message=path_stop_notice;path_stop_notice=""
	if ui_mode in ["map","battle","sluice_duel"] or battle_effect>0.:queue_redraw()

func _unhandled_input(event:InputEvent)->void:
	if event is InputEventKey and event.pressed and not event.echo:
		var dirs={KEY_UP:Vector2i.UP,KEY_DOWN:Vector2i.DOWN,KEY_LEFT:Vector2i.LEFT,KEY_RIGHT:Vector2i.RIGHT}
		if dirs.has(event.keycode) and ui_mode=="map":
			path.clear();step_to(player+dirs[event.keycode])
		elif event.keycode==KEY_E and ui_mode=="map":
			interact()
	if event is InputEventMouseButton and event.pressed and event.button_index==MOUSE_BUTTON_LEFT:
		var at:Vector2=event.position
		for k in buttons:
			if (buttons[k] as Rect2).has_point(at):
				handle_button(k)
				return
		if ui_mode=="map" and map_rect.has_point(at):
			var c:=Vector2i(floor((at.x-map_rect.position.x)/TILE)+player.x-4,floor((at.y-map_rect.position.y)/TILE)+player.y-4)
			queue_travel(c)
			move_clock=0.17

func region_snapshot()->Dictionary:
	var cells:Array=[]
	for c in visited:cells.append([c.x,c.y])
	return {"player":[player.x,player.y],"visited":cells,"gate":gate_open,"coffin":coffin_open,"trap":trap_seen,"front":front_level,"back":back_level,"platform":platform_ready,"check_valve":check_valve,"mech":region_mech.duplicate(true)}

func enter_tomb(id:String)->bool:
	if surface!="town" or not regions.available(id,world_flags):
		message="尚未取得前置线索，不能进入。";return false
	region_states[region_id]=region_snapshot()
	region_id=id;surface="tomb";ui_mode="map";path.clear()
	var data:Dictionary=region_states.get(id,{})
	gate_open=bool(data.get("gate",false));coffin_open=bool(data.get("coffin",false));trap_seen=bool(data.get("trap",false))
	front_level=int(data.get("front",2));back_level=int(data.get("back",0))
	platform_ready=bool(data.get("platform",false));check_valve=bool(data.get("check_valve",false))
	region_mech=data.get("mech",regions.initial()).duplicate(true)
	player=entry_point();visited.clear();oxygen=100
	for v in data.get("visited",[]):
		if v is Array and v.size()==2:visited[Vector2i(int(v[0]),int(v[1]))]=true
	reveal();message="进入沉灯浦。" if id=="T01" else regions.DESC[id].name
	save_progress();return true

func interact_region()->void:
	if region_id=="T01_REVISIT":
		interact_inner();return
	var d:Dictionary=regions.DESC[region_id]
	var t:=cell(player)
	if region_id=="T11" and t=="L":
		if south_end.ready(self):ui_mode="south_rescue";path.clear();message="有人在门内等候救援。";return
		message="仍缺当代船行锁印及王陵实证，先调查。";return
	if region_id=="T11" and t=="N":
		ui_mode="south_door";path.clear();message="九户门前，先听后叩。";return
	if region_id=="T12" and t in ["X","Y","Z"]:
		message=regions.inspect(region_id,t,region_mech);gate_open=regions.gate(region_id,region_mech);TombAudio.play_cue(10);reveal();return
	if region_id=="T06" and t in ["E","I","L","X","Y","Z","K","J"]:
		interact_imperial(t);return
	match t:
		"U":
			if south_regions.deep(region_id):oxygen=100;message="在深处气龛换气。";TombAudio.play_cue(6)
		"A","F","R","V","Q":
			if region_id=="T05" and t=="V":
				if region_mech.clues.get("A",false):
					if not region_mech.heat:
						var f:=mini(2,int(party.inventory.food));var o:=1 if party.inventory.oil>1 else 0
						party.inventory.food-=f;party.inventory.oil-=o
						region_mech["stored"]={"food":f,"oil":o}
						region_mech.heat=true;message="行李挂至外索，托管干粮%d、灯油%d。"%[f,o]
					else:message="行李已托管，回桥头可取回。"
				else:message="先查看风旗和倒悬铜坠。"
			else:
				message=regions.inspect(region_id,t,region_mech)
			if south_regions.deep(region_id) and south_regions.deep_air(region_id,t,region_mech):oxygen=100
			gate_open=regions.gate(region_id,region_mech)
			TombAudio.play_cue(10)
			reveal()
		"E":
			if not region_mech.e:
				region_mech.e=true;party.evidence[d.e]=true;world_flags[d.e]=true
				message="收录"+d.e+"："+d.clue;TombAudio.play_cue(3)
			else:message="证据已收录。"
		"M":start_battle(d.mob)
		"B":
			if resolved.get(d.mini,false):message="守卫已截停。"
			else:ui_mode="mini_choice";path.clear();message=d.mini_prompt
		"D":
			if resolved.get(d.guardian,false):message="守卫已截停。"
			elif not resolved.get(d.mini,false):message="先处理小首领。"
			else:ui_mode="guardian_choice";path.clear();message=d.guardian_prompt
		"K":
			if resolved.get(d.guardian,false) and not world_flags.get(d.k,false):
				world_flags[d.k]=true;TombAudio.play_cue(17);message="取得"+d.k+"，保留原始线索。"
				if region_id=="T03":party.invitations.sang=true
				if region_id=="T05":message="北峡停轮，须返航沉灯浦检修龛辨认两人。";world_flags["NORTH_STOPPED"]=true
			else:message="主线线索已登记或守卫尚未截停。"
		"O":
			if not relics.has(d.o):
				relics[d.o]={"name":d.relic,"ownership":d.owner,"condition":"原痕保留"};TombAudio.play_cue(3);message="得到旧物"+d.relic+"，保留出处。"
			else:message="已记录旧物。"
		"S":
			ui_mode="camp";path.clear()
			if region_id=="T05" and region_mech.get("stored") is Dictionary:
				var stored:Dictionary=region_mech.stored
				for item in ["food","oil"]:party.inventory[item]+=int(stored.get(item,0))
				region_mech.erase("stored")
			if region_id=="T11":
				var escorted:int=south_end.escort_return(self)
				if escorted>0:message="已护送%d人至营地。"%escorted
			if world_flags.get(d.k,false):
				if not world_flags.get("RETURNED_"+region_id,false):
					party.silver+=36;world_flags["RETURNED_"+region_id]=true
				message="完成"+d.name+"并返营。"
			else:message="回到营地，准备物资。"
		_:message="此处没有可操作机关。"

func interact_imperial(t:String)->void:
	if t in ["E","I","L"]:
		var dates:Dictionary=region_mech.get("dates",{})
		dates[t]=true;region_mech["dates"]=dates
		region_mech.e=true
		message={"E":"医牍记五月初六。","I":"雨闸令记五月初八。","L":"发丧榜记八月十六。"}[t]
		if dates.size()==3:
			world_flags["E06"]=true;party.evidence["E06"]=true;message="三份日期均拓下，收录E06三日拓。"
		TombAudio.play_cue(2)
	elif t in ["X","Y","Z"]:
		if not resolved.get("imperial_guard",false):
			message="须先截停千秋君，听案桌三轨方可打开。";return
		var track:Dictionary=region_mech.get("tracks",{})
		if t=="Y" and not track.get("X",false):message="先校工台轨的铁响。";return
		if t=="Z" and not track.get("Y",false):message="先对齐缆轮轨。";return
		track[t]=true;region_mech["tracks"]=track;TombAudio.play_cue(17)
		message={"X":"工台轨：十二孩子依次过门。","Y":"缆轮轨：铁臂撞石，陆荷割缆。","Z":"宽簧：门外回声与两轨铁响对齐。"}[t]
	elif t=="K":
		if not resolved.get("imperial_guard",false) or region_mech.get("tracks",{}).size()!=3:
			message="需要三个轨道对齐同一声铁响。";return
		if not world_flags.get("K06",false):
			world_flags["K06"]=true;world_flags["FINAL_READY"]=true
			TombAudio.play_cue(18);message="听案桌三轨复原，收录K06。结局由你另外决定。"
			if not qa:saves.write(save_path+".before_final",payload())
		else:message="同一铁响已对齐，证物仍可回访。"
	elif t=="J":
		if not hearing.ready(world_flags):message="三轨未对齐，不能选择结局。"
		elif hearing.result!="":ui_mode="ending"
		else:ui_mode="hearing";path.clear();message="四种结局相互独立，最后一击不会替你选。"

func finish_ending(kind:String)->bool:
	if not hearing.make(kind,world_flags,surface=="town"):
		message="条件或再次确认尚不足。";return false
	world_flags["ENDING"]=kind
	if kind=="G01":world_flags["DRUM_DESTROYED"]=true;world_flags["ORIGINAL_REPLAYABLE"]=false
	if kind=="G03":world_flags["PUBLIC_WOOD_HANDS"]=12
	if kind=="G04":world_flags["PUBLIC_WOOD_HANDS"]=12-hearing.affected.size()
	ui_mode="ending";message=hearing.RESULTS[kind].name
	TombAudio.play_cue(18);save_progress();return true

func interact_inner()->void:
	match cell(player):
		"A":
			region_mech["pressure"]=true;gate_open=true;TombAudio.play_cue(9);message="外门手轮泄压，内廊水位下降。";reveal()
		"F":
			if gate_open:region_mech["lu"]=true;message="在缆轮下辨认陆荷，红篓把仍在。"
		"V":
			if gate_open:region_mech["shen"]=true;message="在检修龛辨认沈鹤年，留下最后工票。"
		"R":
			if region_mech.get("lu",false) and region_mech.get("shen",false):
				region_mech["basket"]=true;message="分别收存两人的遗物，乔苇红篓已拉到干地。";TombAudio.play_cue(3)
			else:message="须辨认两处遗物，不能混为一份。"
		"K":
			if gate_open and region_mech.get("basket",false):
				world_flags["INNER_GALLERY"]=true;world_flags["K05"]=true;message="从母筒取得双工台拓图与两条旧缆。";TombAudio.play_cue(17)
			else:message="先泄压并辨认两位失踪者。"
		"S":
			ui_mode="camp";path.clear()
			if world_flags.get("K05",false):
				if not world_flags.get("RETURNED_T01_REVISIT",false):party.silver+=22
				world_flags["RETURNED_T01_REVISIT"]=true
				message="带回母筒，帝陵路线可开启。"
			else:message="检修内廊营地。"
		_:message="内廊潮湿，沿检修标记继续。"

func start_battle(kind:String)->bool:
	if resolved.get(kind,false):
		message="守卫已经停下，不会重复掉落。";return false
	if kind=="lamp" and not resolved.get("pole",false):
		message="需先截停撑篙翁。";return false
	if region_id!="T01" and kind==regions.DESC[region_id].guardian and not resolved.get(regions.DESC[region_id].mini,false):
		message="先处理小首领。";return false
	if not battle.begin(party,kind):
		message="队员无法战斗，请回营地休整。";return false
	path.clear();ui_mode="battle";battle_effect=0.;battle_reward=0
	message=battle.log
	TombAudio.play_cue(15)
	return true

func play_battle(action:String)->void:
	if not battle.act(action):
		message="当前气力、体力或战斗状态不允许该动作。";return
	battle_effect=.44 if action in ["attack","skill"] else .14
	battle_log=battle.log;message=battle.log
	if action=="attack" or (action=="skill" and battle.last_actor in ["shen","qiao"]):TombAudio.play_cue(12)
	if battle.outcome=="victory":
		resolved[battle.encounter_id]=true
		route_choices[battle.encounter_id]="battle"
		battle_reward=battle.reward;party.silver+=battle_reward
		party.add_loot("food",1 if battle.encounter_id=="m" else 2)
		party.add_loot("scrap",1 if battle.SPECS[battle.encounter_id].kind=="mob" else 2)
		ui_mode="battle_result";message="守卫停下，获得%d银元。"%battle_reward
	elif battle.outcome=="fled":
		ui_mode="map";message="已撤离，无战利品。"
	elif battle.outcome=="defeat":
		ui_mode="battle_result";message="战败，撤回营地。部分物资遗失。"
		party.inventory.food=maxi(0,party.inventory.food-2)
		party.silver=maxi(0,party.silver-8)
		for id in party.roster:party.members[id].hp=maxi(1,party.members[id].hp)
		if region_id=="T11":south_end.interrupted(self)
		player=entry_point();reveal()
	if not battle.active:save_progress()

func handle_button(k:String)->void:
	if k=="南海物资" and surface=="town":
		if south_market.open_contact(self):ui_mode="south_market";message="南海引航与潜水工具。"
		else:message="须先完成南海序章。"
		queue_redraw();return
	if k=="南海结案" and surface=="town":
		if south_end.init_case(self):ui_mode="south_resolution";message="南海旧案及当下证词分开记录。"
		else:message="须完成六墓返航、E11/E12与黑陨石。"
		queue_redraw();return
	if ui_mode=="south_resolution":
		if k=="准备救援":
			message="已备锯子、救援绳与一次补给。" if south_end.prepare(self) else "救援工具已领取。"
			save_progress();queue_redraw();return
		if k.begins_with("南海结局:"):
			var id:=k.substr(5)
			if south_end.ending(self,id):message="第二卷结局："+south_end.RESULTS[id].title;TombAudio.play_cue(18);save_progress()
			else:message="证物、救援条件不足，或结局已确认。"
			queue_redraw();return
	if ui_mode=="south_rescue" and k=="救援此人":
		message="已解开新横木，此人愿随队到入口。走回营地后才登记平安。" if south_end.release(self) else "需要救援工具、实际活声证据，或此人已释放。"
		TombAudio.play_cue(10);save_progress();queue_redraw();return
	if ui_mode=="south_door" and k.begins_with("南海门:"):
		if region_id!="T11" or cell(player)!="N":return
		var id:=south_regions.door_id(player)
		message=south_regions.door_command(region_mech,id,k.substr(4))
		TombAudio.play_cue(1 if k.ends_with("叩门") else 2);reveal();save_progress();queue_redraw();return
	if k=="南海来信":
		if south.eligible(self) and surface=="town":
			ui_mode="south_port";path.clear();message="第二卷 · 南海鬼船。"
		else:message="须在第一卷任一结局后回到白芦镇。"
		queue_redraw();return
	if ui_mode=="south_port" and k=="南海航线":
		if south.eligible(self) and world_flags.get("V2_OPEN",false):ui_mode="south_ferry";message="南海各墓按前一墓返航记录开启。";queue_redraw()
		return
	if ui_mode=="south_port" and k=="南海补给":
		if south.claim_departure(self):
			message="渔村出航支援：80银元、灯油与干粮。";TombAudio.play_cue(3);save_progress()
		else:message="出航物资已经领过。"
		queue_redraw();return
	if ui_mode=="south_port" and k.begins_with("南海:"):
		if south.step(self,k.substr(3)):
			message="南海笔录已保存。";TombAudio.play_cue(2);save_progress()
		else:message="请依次查读线索。"
		queue_redraw();return
	if ui_mode=="sluice_duel":
		if k=="返回":ui_mode="mini_choice";return
		if not k.begins_with("栅:"):return
		var cmd:=k.substr(2)
		if not sluice_duel.command(cmd,party):
			message=sluice_duel.text;return
		message=sluice_duel.text
		if sluice_duel.cue>0:TombAudio.play_cue(sluice_duel.cue)
		if sluice_duel.just_hit>0:TombAudio.play_cue(13)
		match sluice_duel.result:
			"divert":
				resolved["pole"]=true;route_choices["pole"]="lure";region_mech["sluice_drained"]=true;message="木篙撞破排水栅，检修路退水。";ui_mode="map";reveal();save_progress()
			"broken":
				resolved["pole"]=true;route_choices["pole"]="battle";party.silver+=24;ui_mode="map";message="渡偶已拆，须回水轮再退一格。";save_progress()
			"retreat":
				ui_mode="map";message="已撤离，排水栅仍未通。";save_progress()
			"lost":
				ui_mode="map";player=entry_point();reveal();message="负伤撤回入口。";save_progress()
		return
	if k in ["日志","舆图"]:TombAudio.play_cue(2)
	elif k not in ["交互","鉴看","复原底片","带罐","罐换油粮","战斗:attack","战斗:skill"]:TombAudio.play_cue(1)
	if ui_mode=="battle":
		if k.begins_with("目标:"):
			battle.select_enemy(k.substr(3).to_int())
		elif k.begins_with("战斗:"):
			play_battle(k.substr(3))
		return
	if ui_mode=="mini_choice" and region_id!="T01":
		var d:Dictionary=regions.DESC[region_id]
		if k=="诱导破栅":
			if regions.mini_ready(region_id,region_mech):
				resolved[d.mini]=true;route_choices[d.mini]="mechanism";TombAudio.play_cue(10);ui_mode="map";message=d.mini_alt+"成功，守卫停下。"
				if region_id=="T04":world_flags["MASK_GUEST_RELEASED"]=true
				save_progress()
			else:message="先检查对应机关和环境线索。"
		elif k=="正面迎战":start_battle(d.mini)
		elif k=="返回":ui_mode="map"
		return
	if ui_mode=="guardian_choice" and region_id!="T01":
		var d:Dictionary=regions.DESC[region_id]
		if k=="插闩截停":
			if regions.guardian_ready(region_id,region_mech):
				resolved[d.guardian]=true;route_choices[d.guardian]="mechanism";TombAudio.play_cue(10);ui_mode="map";message=d.guard_alt+"成功。";reveal();save_progress()
			else:message="需完成环境机关、证据及配重/暖路。"
		elif k=="断链迎战":start_battle(d.guardian)
		elif k=="返回":ui_mode="map"
		return
	if ui_mode=="mini_choice":
		if k=="诱导破栅":
			if back_level>=2 and (party.roster.has("qiao") or party.members.shen.weapon=="bamboo_pole"):
				sluice_duel=preload("res://sluice_duel.gd").new();ui_mode="sluice_duel";message="拔篙时才可敲栅，顶篙时应侧闪。";path.clear()
			else:message="需要抬高后池，乔苇或撑篙可辅助诱导。"
		elif k=="正面迎战":start_battle("pole")
		elif k=="返回":
				if ui_mode in ["forced_warning","forced_confirm"]:
					hearing.cancel();ui_mode="hearing"
				elif ui_mode=="hearing":ui_mode="map"
				elif ui_mode in ["south_door","south_rescue"]:ui_mode="map"
				elif ui_mode in ["south_resolution","south_market"]:ui_mode="south_port"
				elif ui_mode=="south_ferry":ui_mode="south_port"
				elif ui_mode=="relic_detail":ui_mode="relic"
				elif ui_mode=="orders":ui_mode="workshop"
				elif ui_mode in ["shop_detail","relic","ledger"]:ui_mode="shop"
				elif surface=="town":ui_mode="town"
				else:ui_mode="map"
		return
	if ui_mode=="guardian_choice":
		if k=="插闩截停":
			if platform_ready and check_valve and evidence:
				resolved["lamp"]=true;route_choices["lamp"]="latch";front_level=1;back_level=1;TombAudio.play_cue(10);TombAudio.play_cue(9);message="认出空灯座，落下浮筒并插闩截停灯母。";ui_mode="map";reveal();save_progress()
			else:message="须查看水尺、借浮棺登台并锁定止回板。"
		elif k=="断链迎战":start_battle("lamp")
		elif k=="返回":
				if ui_mode in ["forced_warning","forced_confirm"]:
					hearing.cancel();ui_mode="hearing"
				elif ui_mode=="hearing":ui_mode="map"
				elif ui_mode in ["south_door","south_rescue"]:ui_mode="map"
				elif ui_mode in ["south_resolution","south_market"]:ui_mode="south_port"
				elif ui_mode=="south_ferry":ui_mode="south_port"
				elif ui_mode=="relic_detail":ui_mode="relic"
				elif ui_mode=="orders":ui_mode="workshop"
				elif ui_mode in ["shop_detail","relic","ledger"]:ui_mode="shop"
				elif surface=="town":ui_mode="town"
				else:ui_mode="map"
		return
	if ui_mode=="battle_result":
		if k=="返回":
			ui_mode="camp" if battle.outcome=="defeat" else "map"
		return
	var chosen:String=party.selected()
	var camp:=surface=="town" or cell(player)=="S"
	if k.begins_with("玩法:"):
		message="扩展玩法已执行。" if registry.trigger_play(k.substr(3),self) else "玩法不可用。"
	elif k.begins_with("剧情:"):
		message="剧情记录已更新。" if registry.trigger_story(k.substr(3),self) else "剧情条件未满足。"
	elif k.begins_with("进入扩展:"):
		enter_tomb(k.substr(5))
	elif k.begins_with("买物资:"):
		message="物资购买成功。" if party.buy(k.substr(4),camp) else "物资、地点、负重或银元不足。"
	elif k.begins_with("旧录:"):
		relic_pick=k.substr(3);ui_mode="relic_detail"
	elif k.begins_with("旧物:"):
		shop_pick=k.substr(3);ui_mode="shop_detail";detail_text="查看物品现况和归属后再决定。"
	elif k.begins_with("队员"):
		var i:int=k.substr(2).to_int()
		if i>=0 and i<party.roster.size():party.active_index=i
		ui_mode="party";path.clear()
	elif k.begins_with("买器:"):
		var gear:String=k.substr(3)
		var req:bool=bool(world_flags.get("V2_OPEN" if gear.begins_with("south_") else ("K01" if gear=="iron_blade" else "K03"),false))
		message="购入器具，尚未装备。" if party.buy_gear(gear,surface=="town",req) else "需前置线索、银元和行囊空间。"
	elif k.begins_with("工单:"):
		var oid:String=k.substr(3)
		message="工单已完成，工钱与工料分别记账。" if shop.complete_order(party,oid,world_flags,surface=="town") else "条件不足或已结清。"
	elif k.begins_with("装备:"):
		var item:=k.substr(3)
		message="已装备。 " if party.equip(chosen,item) else "装备不可用或已经穿戴。"
	elif k.begins_with("邀请:"):
		message="同伴同意加入。" if party.invite(k.substr(3),camp) else "需回营地且获得同伴同意。"
	else:
		match k:
			"交互":interact()
			"行囊":ui_mode="bag";path.clear()
			"队伍":ui_mode="party";path.clear()
			"舆图":ui_mode="atlas";path.clear()
			"日志":ui_mode="log";path.clear()
			"返回":
				if ui_mode in ["forced_warning","forced_confirm"]:
					hearing.cancel();ui_mode="hearing"
				elif ui_mode=="hearing":ui_mode="map"
				elif ui_mode in ["south_door","south_rescue"]:ui_mode="map"
				elif ui_mode in ["south_resolution","south_market"]:ui_mode="south_port"
				elif ui_mode=="south_ferry":ui_mode="south_port"
				elif ui_mode=="relic_detail":ui_mode="relic"
				elif ui_mode=="orders":ui_mode="workshop"
				elif ui_mode in ["shop_detail","relic","ledger"]:ui_mode="shop"
				elif surface=="town":ui_mode="town"
				else:ui_mode="map"
			"用干粮":message="体力恢复。" if party.use_food(chosen) else "体力已满或干粮不足。"
			"包扎":message="伤势有所缓解。" if party.use_bandage(chosen) else "无伤势或绷带不足。"
			"添灯油":message="添进一瓶备用灯油。" if party.use_oil() else "无需添油或备用灯油已用尽。"
			"买干粮":message="购买一份干粮。" if party.buy("food",camp) else "余额不足、行囊已满或不在营地。"
			"买灯油":message="购买一瓶灯油。" if party.buy("oil",camp) else "余额不足、行囊已满或不在营地。"
			"买绷带":message="购买一份绷带。" if party.buy("bandage",camp) else "余额不足、行囊已满或不在营地。"
			"买铜件":message="购买一份修器铜件。" if party.buy("scrap",surface=="town") else "银元、负重或地点不足。"
			"锻造武器":message="当前武器强化一级，属性实际提升。" if party.improve(chosen,"weapon",surface=="town") else "需在镇上且装备、铜件及银元充足，最高三级。"
			"锻造护具":message="当前护具强化一级，属性实际提升。" if party.improve(chosen,"body",surface=="town") else "需在镇上且装备、铜件及银元充足，最高三级。"
			"工坊":ui_mode="workshop";path.clear()
			"下一页":shop_page=(shop_page+1)%maxi(1,ceili(shop.CATALOG.size()/4.0))
			"墓区翻页":
				ferry_page=(ferry_page+1)%maxi(1,ceili((regions.MAPS.size()+1)/7.0))
			"招募翻页":recruit_page=(recruit_page+1)%maxi(1,ceili((party.PEOPLE.size()-1)/4.0))
			"扩展玩法":ui_mode="extensions"
			"镇上工单":ui_mode="orders"
			"休整":message="支付10银元，队伍休整完毕。" if party.rest(camp) else "无需休整、余额不足或不在营地。"
			"卸下武器":message="武器收回行囊。" if party.unequip(chosen,"weapon") else "没有装备武器。"
			"卸下护具":message="护具收回行囊。" if party.unequip(chosen,"body") else "没有装备护具。"
			"离队":
				message="同伴留在营地，随时可以回来。" if party.dismiss(chosen,camp) else "剩余队员背不动这些物资，请先寄存干粮。"
			"寄粮","取存粮":
				var near_cache:=surface=="tomb" and region_id=="T01" and cell(player)=="C" and coffin_open
				if ui_mode!="bag" or not (near_cache or camp):return
				var stock:int=party.stored_rice if near_cache else party.town_rice
				if k=="寄粮":
					if food<=0:
						message="身上已经没有干粮。"
						return
					food-=1
					stock+=1
					message="留下一份干粮，回来还可以取。"
				else:
					var taken:=party.add_loot("food",stock)
					stock-=taken
					message="取回 %d 份粮，原处还剩 %d 份。"%[taken,stock]
				if near_cache:party.stored_rice=stock
				else:party.town_rice=stock
			"带罐":
				if ui_mode!="bag" or surface!="tomb" or region_id!="T01" or cell(player)!="C" or not coffin_open:return
				if party.jar_location=="bag":
					party.jar_location="vault"
					message="把罐子放回棺旁。"
				elif party.jar_location=="vault":
					var missing:=party.weight()+party.JAR_WEIGHT-party.capacity()
					if missing>0:message="行囊还差 %d 斤，寄存干粮可以腾空。"%missing
					else:
						party.jar_location="bag"
						message="带上青花罐，回镇后可在补给铺换油粮。"
						TombAudio.play_cue(3)
			"罐换油粮":
				if ui_mode!="supplies" or surface!="town" or party.jar_location!="bag":return
				if party.weight()>party.capacity():return
				party.jar_location="traded"
				party.add_loot("oil",2)
				party.add_loot("food",4)
				shop.record("青花罐换两瓶油及四份粮",0)
				message="换到两瓶灯油和四份干粮，已记账。"
				TombAudio.play_cue(3)
			"返镇":
				if cell(player)=="S":
					surface="town";ui_mode="town";path.clear();message="回到白芦镇，听瓦斋灯火仍亮。"
			"听瓦斋":ui_mode="shop";detail_text="旧物来源须清楚，证物不可出售。"
			"补给铺":ui_mode="supplies"
			"渡口":ui_mode="ferry"
			"进入沉灯浦":
				enter_tomb("T01")
			"进入乌牙关":enter_tomb("T02")
			"进入药谷":enter_tomb("T03")
			"进入镜山":enter_tomb("T04")
			"进入绝梁祠":enter_tomb("T05")
			"进入检修内廊":enter_tomb("T01_REVISIT")
			"进入帝陵":enter_tomb("T06")
			"公秤棚":
				if surface=="town":ui_mode="public_hearing";message="记录与旧榜在此，可请本人确认意愿。"
			"先拉贺满仓":
				if not world_flags.get("K01",false):
					world_flags["HE_FIRST"]=true;message="先照顾贺满仓，他愿补名册。"
				else:message="此次早段决定已经结束。"
			"询问林厚":
				if world_flags.get("E02",false) and world_flags.get("E03",false):
					world_flags["LIN_TESTIFIES"]=true;message="林厚看过证据，自愿出面指认。"
				else:message="他还需看调运联和试书，自愿决定。"
			"毁掉总鼓":finish_ending("G01")
			"私下归还":finish_ending("G02")
			"公开听案":
				if hearing.request_public(world_flags):
					ui_mode="map";message="带公共证物回白芦公秤棚，不播放个人旧声。"
				else:message="公开听案需E01、E04、E05，证物不足可回访。"
			"木手演示":finish_ending("G03")
			"强行公演":
				hearing.cancel();ui_mode="forced_warning";message="乔苇明确拒绝公开重演，强行公演会产生侵害。"
			"坚持重接":
				hearing.confirm_forced(world_flags);ui_mode="forced_confirm";message="请再次确认：将迫使在场者重复旧动作。"
			"强演确认":
				if hearing.confirm_level==1:
					hearing.confirm_forced(world_flags);finish_ending("G04")
			"放弃强演":
				hearing.cancel();ui_mode="hearing";message="已取消强行公演，可另选。"
			"查看结局":ui_mode="ending"
			"回到城镇":
				surface="town";ui_mode="town";player=entry_point();world_flags["POSTGAME"]=true;message="结局已独立记录。可继续经营与重访所有已解锁墓区。"
			"鉴看":
				detail_text=shop.inspect(shop_pick);message="已登记材质和来源。";TombAudio.play_cue(2)
			"收购":
				message="收购成功，已记账。" if ((shop_pick!="south_compass" or world_flags.get("V2_OPEN",false)) and shop.buy(party,shop_pick)) else "余额、来源条件不足或这件旧物已不在货架。"
			"修复":
				message="修复成功，工料已记账。" if shop.repair(party,shop_pick) else "须先收购鉴看且有足够银元。"
			"转售":
				message="转售成功，已记账。" if shop.sell(party,shop_pick) else "须拥有并鉴看；有主证物不可卖。"
			"修补茶杯":
				message="完成一次修补，收入18银元。" if shop.work(party) else "这笔工钱已经结清。"
			"流水":ui_mode="ledger"
			"旧物档案":ui_mode="relic";relic_pick="O01";relic_page=0
			"旧物翻页":relic_page=(relic_page+1)%maxi(1,ceili(relics.size()/6.0))
			"复原底片":
				if world_flags.get("K02",false) and world_flags.get("K03",false) and world_flags.get("RETURNED_T02",false) and world_flags.get("RETURNED_T03",false):
					world_flags["PHOTO_READY"]=true;TombAudio.play_cue(2);message="温绫复原完整底片，镜山路线显现。"
				else:message="需要乌牙关框距、药谷显纹纸和回镇。"
			"保留原痕":message="保留旧物原痕。" if shop.handle_relic(relic_pick,relics,"preserve") else "尚无旧物或已移交。"
			"展出原痕":message="只展示原痕与出处，不公开个人旧声。" if shop.handle_relic(relic_pick,relics,"display") else "尚无旧物或已移交。"
			"交乡约所":message="交乡约所登记待认领，不计作交易。" if shop.handle_relic(relic_pick,relics,"return") else "尚无旧物或已移交。"
			"紧急返营":
				if lamp<=0 and surface=="tomb" and cell(player)!="S":
					if region_id=="T11":south_end.interrupted(self)
					player=entry_point();path.clear();party.silver=maxi(0,party.silver-8);party.hurt("shen",18,true);ui_mode="camp";reveal()
					message="摸黑返营，损失8银元并受了伤。"
				else:message="尚有灯光，可以沿旧路返回。"
	save_progress()
	queue_redraw()

func txt(p:Vector2,s:String,sz:int=18,col:Color=IVORY)->void:
	draw_string(FONT,p,s,HORIZONTAL_ALIGNMENT_LEFT,-1,sz,col)

func panel(r:Rect2,bg:Color=Color("#24201a"),edge:Color=Color("#655643"))->void:
	draw_rect(r,bg);draw_rect(r,edge,false,1.0)

func btn(k:String,r:Rect2,label: String="")->void:
	buttons[k]=r
	panel(r,Color("#312a20"),Color("#8a7150"))
	var caption:=label if not label.is_empty() else k
	var sz:=18 if caption.length()>5 else 21
	var sw:=FONT.get_string_size(caption,HORIZONTAL_ALIGNMENT_LEFT,-1,sz)
	txt(Vector2(r.position.x+(r.size.x-sw.x)/2,r.position.y+32),caption,sz,GOLD)

func _draw()->void:
	screen=get_viewport_rect().size
	var sw:=screen.x
	var sh:=screen.y
	footer_y=sh-145.
	buttons.clear()
	draw_rect(Rect2(Vector2.ZERO,screen),Color("#100e0b"))
	draw_rect(Rect2(0,0,sw,62),Color("#251f18"))
	txt(Vector2(19,36),"盗 墓 笔 录",29,GOLD)
	txt(Vector2(sw-185,34),"白芦镇 · 镇上" if surface=="town" else ("沉灯浦 · 一层" if region_id=="T01" else regions.DESC[region_id].name.substr(0,9)),19,IVORY)
	draw_line(Vector2(14,56),Vector2(sw-14,56),Color("#6b5742"),1.)
	var card_w:float=(sw-28.)/party.roster.size()
	for i in range(party.roster.size()):
		var id:String=party.roster[i]
		var m:Dictionary=party.members[id]
		var spec:Dictionary=party.PEOPLE[id]
		var r:=Rect2(14+i*card_w,70,card_w-4,106)
		panel(r,Color("#24201a"),GOLD if i==party.active_index else Color("#655643"))
		if ui_mode not in ["battle","battle_result"]:buttons["队员%d"%i]=r
		var pw:=minf(68.,r.size.x*.34)
		var pic:Texture2D=null
		if id=="shen":pic=portraits[0]
		if id=="qiao":pic=portraits[1]
		if extra_portraits.has(id):pic=extra_portraits[id]
		if pic:draw_texture_rect_region(pic,Rect2(r.position+Vector2(5,5),Vector2(pw,94)),Rect2(Vector2.ZERO,pic.get_size()),Color(.83,.79,.69))
		else:
			draw_rect(Rect2(r.position+Vector2(5,5),Vector2(pw,94)),Color("#3a3025"))
			txt(r.position+Vector2(10,54),spec.name.substr(0,1),26,GOLD)
		var bx:=r.position.x+pw+10
		var bw:=r.end.x-bx-7
		txt(Vector2(bx,r.position.y+25),spec.name,18,GOLD)
		txt(Vector2(bx,r.position.y+48),"%d/%d"%[m.hp,spec.max_hp],14)
		draw_rect(Rect2(bx,r.position.y+55,bw,7),Color("#34231e"))
		draw_rect(Rect2(bx,r.position.y+55,bw*m.hp/float(spec.max_hp),7),Color("#874336"))
		draw_rect(Rect2(bx,r.position.y+70,bw,6),Color("#29291d"))
		draw_rect(Rect2(bx,r.position.y+70,bw*m.stamina/float(spec.max_stamina),6),Color("#898452"))
		txt(Vector2(bx,r.position.y+94),"伤%d"%m.wound,13,Color("#ae8b75"))
	panel(Rect2(14,188,sw-28,42),Color("#211c17"))
	txt(Vector2(28,216),"油%02d 粮%02d 气%03d 银%d 负重%d/%d"%[lamp,food,oxygen,party.silver,party.weight(),party.capacity()],19,GOLD)
	if ui_mode=="map":
		draw_map()
	elif ui_mode in ["battle","battle_result"]:
		draw_battle()
	elif ui_mode in ["town","shop","shop_detail","supplies","ferry","ledger","relic","relic_detail","workshop","orders","extensions","hearing","forced_warning","forced_confirm","public_hearing","ending","south_port","south_ferry","south_door","south_resolution","south_rescue","south_market"]:
		draw_town()
	else:
		draw_overlay()
	panel(Rect2(14,footer_y,sw-28,60),Color("#1b1713"))
	var line:=message if message.length()<30 else message.substr(0,29)+"…"
	txt(Vector2(25,footer_y+24),line,17,IVORY)
	txt(Vector2(25,footer_y+48),"队伍依次行动，敌方意图已标明。" if ui_mode=="battle" else "轻触已照亮的地砖移动，站到机关旁操作。",14,Color("#9b8970"))
	if ui_mode=="map":
		var labels=["行囊","队伍","舆图","日志","交互"]
		for i in range(5):
			btn(labels[i],Rect2(14+i*(sw-26)/5,sh-70,(sw-46)/5,50))
	elif ui_mode=="town":
		var labels=["队伍","行囊","日志"]
		for i in range(3):btn(labels[i],Rect2(14+i*(sw-26)/3.,sh-70,(sw-42)/3.,50))
	elif ui_mode!="battle":
		btn("返回",Rect2(14,sh-70,sw-28,50))

func draw_map()->void:
	var center:=Vector2(screen.x/2,(230.+footer_y)/2)
	map_rect=Rect2(center-Vector2(TILE*4.5,TILE*4.5),Vector2(TILE*9,TILE*9))
	draw_rect(Rect2(12,239,screen.x-24,footer_y-250),Color("#080706"))
	for y in range(9):
		for x in range(9):
			var c:=player+Vector2i(x-4,y-4)
			if not visited.has(c):
				continue
			var code:=cell(c)
			var dist:=Vector2(c-player).length()
			var lit:=line_visible(c) and dist<3.5
			var brightness:=maxf(.15,1.-dist*.22) if lit else .12
			var shade:=Color(brightness,brightness*.89,brightness*.74)
			if region_id!="T01":shade*=regions.DESC[region_id].theme
			var r:=Rect2(map_rect.position+Vector2(x,y)*TILE,Vector2(TILE+0.2,TILE+0.2))
			var index:=posmod(c.x*59+c.y*17,4)
			if code=="#":index+=4
			elif code=="~" or code=="F":index=8
			elif code=="T":index=10
			elif code=="G" and not gate_open:index=11
			draw_texture_rect(tile_images[index],r,false,shade)
			if code=="V":draw_texture_rect(tile_images[13],r.grow(-7),false,shade)
			if code=="C":draw_texture_rect(tile_images[12],r.grow(-3),false,shade)
			if code=="E" and not (evidence if region_id=="T01" else region_mech.e):draw_texture_rect(tile_images[14],r.grow(-7),false,shade)
			if code=="F":draw_texture_rect(tile_images[12],r.grow(-4),false,shade)
			if code=="R":draw_texture_rect(tile_images[13],r.grow(-6),false,shade)
			if code=="K" and not world_flags.get("K01" if region_id=="T01" else regions.DESC[region_id].k,false):draw_texture_rect(tile_images[11],r.grow(-6),false,shade)
			if code=="O" and not relics.has("O01" if region_id=="T01" else regions.DESC[region_id].o):draw_texture_rect(tile_images[14],r.grow(-11),false,shade)
			if code=="A":draw_texture_rect(tile_images[15],r.grow(-12),false,shade)
			if code=="Q":draw_texture_rect(tile_images[11],r.grow(-8),false,shade)
			if code in ["X","Y","Z","J","I","L"]:draw_texture_rect(tile_images[10],r.grow(-6),false,shade)
			if code in ["B","D","M"]:
				var kind:String=regions.enemy(region_id,code)
				if not resolved.get(kind,false):
					draw_texture_rect(battle_art[kind],r.grow(-9),false,shade*1.4)
				else:draw_rect(r.grow(-16),Color("#544a38")*brightness,false,1)
			if code=="S":draw_rect(r.grow(-11),shade*1.5,false,2)
	draw_texture_rect(shade_texture,Rect2(center-Vector2(112,112),Vector2(224,224)),false,Color(1,1,1,0.75+0.15*sin(elapsed*5.)))
	draw_circle(center+Vector2(0,8),15,Color(0.03,0.025,0.02,0.9))
	draw_texture_rect(tile_images[15],Rect2(center-Vector2(19,19),Vector2(38,38)),false)
	draw_line(center,center+Vector2(last_facing)*18,Color("#f0c478"),1.5)

func draw_battle()->void:
	panel(Rect2(15,242,screen.x-30,footer_y-252),Color("#120d09"),Color("#786245"))
	if ui_mode=="battle_result":
		txt(Vector2(32,283),"战斗结束",27,GOLD)
		txt(Vector2(32,343),"守卫已停下" if battle.outcome=="victory" else "队伍撤回营地",24)
		txt(Vector2(32,386),"获得银元 %d"%battle_reward,20)
		txt(Vector2(32,425),"已收录遭遇记录。",19)
		return
	var active_id:String=battle.actor()
	txt(Vector2(30,269),"第%d轮 · %s行动"%[battle.round_no,party.PEOPLE[active_id].name],21,GOLD)
	var n:int=battle.enemies.size()
	var bw:float=(screen.x-52)/float(n)
	for i in range(n):
		var e:Dictionary=battle.enemies[i]
		var box:=Rect2(25+i*bw,288,bw-5,271)
		var image_r:=Rect2(box.position,Vector2(box.size.x,220))
		var fade:=1. if e.hp>0 else .24
		var is_hit:bool=battle_effect>0 and i==battle.target and battle.last_damage>0
		if is_hit:
			image_r.position.x+=sin((.44-battle_effect)*30.)*4.0
		draw_texture_rect(battle_art[e.id],image_r,false,Color(fade,fade*.93,fade*.86))
		draw_rect(image_r,GOLD if battle.target==i else STONE,false,2)
		if is_hit:
			draw_line(image_r.position+Vector2(image_r.size.x*.2,180),image_r.position+Vector2(image_r.size.x*.8,35),Color(1,.76,.45,battle_effect*1.6),5.)
			txt(image_r.position+Vector2(image_r.size.x*.45,110),"-"+str(battle.last_damage),30,Color("#e4aa63"))
		txt(box.position+Vector2(8,241),battle.enemy_name(i),18,GOLD)
		draw_rect(Rect2(box.position+Vector2(8,250),Vector2(box.size.x-16,8)),Color("#31221a"))
		draw_rect(Rect2(box.position+Vector2(8,250),Vector2((box.size.x-16)*e.hp/float(e.max),8)),Color("#873c2c"))
		buttons["目标:%d"%i]=box
		txt(box.position+Vector2(5,281),battle.intent(i) if e.hp>0 else "已停机",15,IVORY)
	txt(Vector2(30,618),"气力 %d/3  ·  %s"%[battle.energy.get(active_id,0),battle.special_name(active_id)],21,GOLD)
	# Lunge silhouette and impact marks are separate from combat state.
	if battle_effect>0 and battle.last_action in ["attack","skill"]:
		var pic:Texture2D=portraits[0] if battle.last_actor=="shen" else portraits[1]
		if extra_portraits.has(battle.last_actor):pic=extra_portraits[battle.last_actor]
		var move:=sin(PI*clampf(battle_effect/.44,0.,1.))*28.
		draw_texture_rect(pic,Rect2(Vector2(420-move,588),Vector2(84,84)),false,Color(1,1,1,battle_effect/.44))
	btn("战斗:attack",Rect2(28,650,232,54),"攻击")
	btn("战斗:guard",Rect2(280,650,232,54),"防御")
	btn("战斗:charge",Rect2(28,715,232,54),"蓄力")
	btn("战斗:skill",Rect2(280,715,232,54),battle.special_name(active_id)+" · 2气力")
	btn("战斗:flee",Rect2(14,screen.y-70,screen.x-28,50),"撤离")

func draw_overlay()->void:
	panel(Rect2(15,242,screen.x-30,footer_y-252),Color("#211b15"))
	match ui_mode:
		"sluice_duel":
			txt(Vector2(30,280),"撑篙翁 · 排水栅",24,GOLD)
			draw_texture_rect(battle_art.pole,Rect2(65,300,410,285),false)
			txt(Vector2(30,604),"当前："+sluice_duel.PREDICT[sluice_duel.phase]+"  耐久 "+str(sluice_duel.hp),20,GOLD)
			txt(Vector2(30,636),sluice_duel.hint(),17)
			var choices=["短击","重击","格挡","敲栅","侧闪","包扎"]
			for i in range(6):btn("栅:"+choices[i],Rect2(28+(i%3)*163.,657+floor(i/3.)*51.,155,46),choices[i])
			btn("栅:撤离",Rect2(28,763,482,44),"撤离")
		"mini_choice":
			var k:String=regions.enemy(region_id,"B")
			txt(Vector2(30,280),battle.SPECS[k].name+" · 小首领",24,GOLD)
			draw_texture_rect(battle_art[k],Rect2(53,302,434,325),false)
			txt(Vector2(30,663),"抬高后池可让它顶穿排水栅。" if region_id=="T01" else regions.DESC[region_id].mini_prompt,18)
			btn("诱导破栅",Rect2(30,692,230,52),"诱导破栅" if region_id=="T01" else regions.DESC[region_id].mini_alt)
			btn("正面迎战",Rect2(276,692,230,52))
		"guardian_choice":
			var k:String=regions.enemy(region_id,"D")
			txt(Vector2(30,280),battle.SPECS[k].name+" · 守墓者",24,GOLD)
			draw_texture_rect(battle_art[k],Rect2(53,302,434,325),false)
			txt(Vector2(30,663),"水尺、浮棺、止回板可解灯阵。" if region_id=="T01" else regions.DESC[region_id].guardian_prompt,18)
			btn("插闩截停",Rect2(30,692,230,52),"插闩截停" if region_id=="T01" else regions.DESC[region_id].guard_alt)
			btn("断链迎战",Rect2(276,692,230,52))
		"bag":
			txt(Vector2(32,280),"旅途行囊",26,GOLD)
			draw_texture_rect(item_images.food,Rect2(32,297,78,78),false)
			txt(Vector2(122,340),"干粮 ×%d"%food,20)
			draw_texture_rect(item_images.oil,Rect2(270,297,78,78),false)
			txt(Vector2(351,337),"备用油 ×%d"%oil_flasks,18)
			txt(Vector2(351,363),"灯油 %d/80"%lamp,17)
			btn("用干粮",Rect2(32,420,208,55))
			btn("添灯油",Rect2(270,420,208,55))
			draw_texture_rect(item_images.bandage,Rect2(32,477,58,58),false)
			txt(Vector2(100,520),"绷带 ×%d"%party.inventory.bandage,20)
			draw_texture_rect(item_images.scrap,Rect2(283,479,52,52),false)
			txt(Vector2(343,520),"铜件 ×%d"%party.inventory.scrap,18)
			btn("包扎",Rect2(32,555,208,55))
			if lamp<=0 and surface=="tomb" and cell(player)!="S":btn("紧急返营",Rect2(270,555,208,55))
			var close:=surface=="tomb" and region_id=="T01" and cell(player)=="C" and coffin_open
			txt(Vector2(32,643),"用药给 "+party.PEOPLE[party.selected()].name+"  ·  证物不占负重",17,GOLD)
			if close or surface=="town" or cell(player)=="S":
				var count:=party.stored_rice if close else party.town_rice
				btn("寄粮",Rect2(32,660,208,50),"棺旁留 1 份粮" if close else "镇上寄 1 份粮")
				btn("取存粮",Rect2(270,660,208,50),"取回余粮 · %d"%count)
			if close and party.jar_location!="traded":
				btn("带罐",Rect2(32,724,446,52),"放回青花罐" if party.jar_location=="bag" else "带走青花罐 · 重十斤")
			elif party.jar_location=="bag":txt(Vector2(32,756),"青花罐重十斤。回白芦镇补给铺可换油粮。",17,GOLD)
		"party":
			var id:String=party.selected()
			var spec:Dictionary=party.PEOPLE[id]
			var m:Dictionary=party.members[id]
			txt(Vector2(32,280),spec.name+" · "+spec.profession,26,GOLD)
			txt(Vector2(32,326),"生命%d/%d  体力%d/%d"%[m.hp,spec.max_hp,m.stamina,spec.max_stamina],20)
			txt(Vector2(32,364),"伤势%d  攻击%d  防护%d"%[m.wound,party.stat(id,"attack"),party.stat(id,"guard")],20)
			txt(Vector2(32,404),"专长："+spec.skill+" · 铜件%d"%party.inventory.scrap,20,GOLD)
			if m.weapon!="" and item_images.has(m.weapon):draw_texture_rect(item_images[m.weapon],Rect2(32,412,36,36),false)
			txt(Vector2(77,441),"武器："+party.EQUIPMENT[m.weapon].name+" +%d"%m.weapon_level if m.weapon!="" else "武器：无",19)
			if m.body!="" and item_images.has(m.body):draw_texture_rect(item_images[m.body],Rect2(32,451,36,36),false)
			txt(Vector2(77,477),"护具："+party.EQUIPMENT[m.body].name+" +%d"%m.body_level if m.body!="" else "护具：无",19)
			btn("卸下武器",Rect2(32,496,208,50))
			btn("卸下护具",Rect2(270,496,208,50))
			var j:=0
			for item in party.stock:
				if party.stock[item]>0:
					btn("装备:"+item,Rect2(32+(j%2)*238,557+(j/2)*54,208,48),party.EQUIPMENT[item].name+" ×%d"%party.stock[item])
					j+=1
			if (cell(player)=="S" or surface=="town") and id!="shen":btn("离队",Rect2(32,711,208,48))
		"camp":
			txt(Vector2(32,280),"渡口营地",26,GOLD)
			txt(Vector2(32,322),"银元 %d   负重 %d/%d"%[party.silver,party.weight(),party.capacity()],20)
			btn("买干粮",Rect2(32,354,208,50),"干粮 · 3银元")
			btn("买灯油",Rect2(270,354,208,50),"灯油 · 8银元")
			btn("买绷带",Rect2(32,420,208,50),"绷带 · 5银元")
			btn("休整",Rect2(270,420,208,50),"休整 · 10银元")
			txt(Vector2(32,526),"同伴 · 自愿同行",23,GOLD)
			var recruit:=0
			var candidates:Array=[]
			for who in party.PEOPLE:
				if who!="shen" and not party.roster.has(who):candidates.append(who)
			for who in candidates.slice(recruit_page*4,recruit_page*4+4):
				var title:String="邀"+party.PEOPLE[who].name+"同行"
				if not party.invitations.get(who,false):
					title="温绫 · 需拓水尺" if who=="wen" else ("桑照 · 赴药谷" if who=="sang" else party.PEOPLE[who].name+" · 尚未同意")
				btn("邀请:"+who,Rect2(32+(recruit%2)*238,546+floor(recruit/2.)*60,208,50),title)
				recruit+=1
			if candidates.size()>4:btn("招募翻页",Rect2(32,661,200,42))
			btn("返镇",Rect2(32,711,446,46),"返回白芦镇")

		"atlas":
			draw_atlas_overview()
		"log":
			if region_id!="T01":
				var d:Dictionary=regions.DESC[region_id]
				txt(Vector2(32,280),d.name,24,GOLD)
				txt(Vector2(32,334),"机关：%s"%("已解" if gate_open else "未解"),20)
				txt(Vector2(32,378),"证物 "+d.e+"：%s"%("已收录" if region_mech.e else "未知"),20)
				txt(Vector2(32,422),"线索 "+d.k+"：%s"%("已收录" if world_flags.get(d.k,false) else "未知"),20)
				txt(Vector2(32,466),"旧物 "+d.o+"：%s"%("已收录" if relics.has(d.o) else "未知"),20)
				return
			txt(Vector2(32,280),"沉灯浦 · 考据记录",25,GOLD)
			txt(Vector2(32,334),"旧水轮：%s"%("解开" if gate_open else "未解"),20)
			txt(Vector2(32,380),"古棺：%s"%("已查看" if coffin_open else "未查看"),20)
			txt(Vector2(32,426),"E01 旧水尺：%s"%("已收录" if evidence else "未知"),20)
			txt(Vector2(32,471),"前池%d / 后池%d"%[front_level,back_level],20)
			txt(Vector2(32,515),"K01 双槽点名轴：%s"%("已收录" if world_flags.get("K01",false) else "未知"),19)
			txt(Vector2(32,559),"O01 缺尾银鳊：%s"%("原痕保留" if relics.has("O01") else "未知"),19)


# Existing explored-map panel is now a useful field sketch. Marks only reflect
# observed cells, never hidden passages or undiscovered puzzle solutions.
func draw_atlas_overview()->void:
	txt(Vector2(32,280),"手绘舆图 · 已探明",25,GOLD)
	var bounds:=Rect2(32,327,screen.x-64.,maxf(100.,footer_y-410.))
	draw_rect(bounds,Color("#181613"))
	var cells:Array[Vector2i]=[]
	var lo:=Vector2i(map_width(),map_height());var hi:=Vector2i.ZERO
	for c in visited:
		if c.x<0 or c.y<0 or c.x>=map_width() or c.y>=map_height():continue
		if cell(c) in ["h","H"] and not accessible(c):continue
		cells.append(c);lo=Vector2i(mini(lo.x,c.x),mini(lo.y,c.y));hi=Vector2i(maxi(hi.x,c.x),maxi(hi.y,c.y))
	if cells.is_empty():return
	var span:=Vector2(hi-lo+Vector2i.ONE)
	var tile:=minf(36.,minf((bounds.size.x-12.)/span.x,(bounds.size.y-12.)/span.y))
	var origin:=bounds.get_center()-span*tile*.5-Vector2(lo)*tile
	var home:=entry_point();var route:=return_route()
	var route_marks:Dictionary={}
	for c in route:route_marks[c]=true
	for c in cells:
		var t:=cell(c)
		var r:=Rect2(origin+Vector2(c)*tile,Vector2.ONE*tile).grow(-.65)
		var col:=Color("#79705a")
		if t=="#":col=Color("#39352c")
		elif not accessible(c):col=Color("#483933")
		elif t=="~" or (south_regions.deep(region_id) and not south_regions.deep_air(region_id,t,region_mech)):col=Color("#405d60")
		draw_rect(r,col)
		if t=="#":continue
		if route_marks.has(c):
			draw_circle(r.get_center(),maxf(1.5,tile*.10),Color("#c6b084"))
		if not route_hazard(c).is_empty():
			var rr:=r.grow(-tile*.19)
			draw_rect(rr,Color("#a25f48"),false,maxf(1.5,tile*.08))
		elif t in ["A","V","F","R","Q","N","U"] and tile>=10.:
			draw_circle(r.get_center(),maxf(1.2,tile*.08),Color("#d2c6a6"))
		if c==home:
			draw_rect(r.grow(-tile*.17),Color("#86a17a"),false,maxf(1.5,tile*.13))
		if c==player:
			draw_circle(r.get_center(),maxf(2.7,tile*.27),Color("#e6be71"))
			draw_circle(r.get_center(),maxf(1.,tile*.11),Color("#30281d"))
	var y:=bounds.end.y+22.
	draw_circle(Vector2(39,310),5,Color("#e6be71"));txt(Vector2(50,315),"自身",15)
	draw_rect(Rect2(108,304,11,11),Color("#86a17a"),false,2.);txt(Vector2(124,315),"入口",15)
	draw_rect(Rect2(182,304,11,11),Color("#a25f48"),false,2.);txt(Vector2(198,315),"险处",15)
	draw_rect(Rect2(255,304,11,11),Color("#405d60"));txt(Vector2(271,315),"水域",15)
	draw_circle(Vector2(337,310),3,Color("#c6b084"));txt(Vector2(347,315),"回程",15)
	if route.is_empty() and player!=home:
		txt(Vector2(32,y),"尚无已知通路，沿原路继续辨认。",17,GOLD)
	else:
		var b:=travel_forecast(route)
		txt(Vector2(32,y),"回程 %d 步 · 灯油 %d（含备用） · 分粮需%d份"%[b.distance,b.lamp,b.food_need],17,GOLD)
		var note:="已探区域，不标记尚未查明的通道。"
		if b.light_short:note="灯火不足，先添油或谨慎撤退。"
		elif b.gas_short:note="这条回程预计耗尽气量，先寻气龛。"
		elif b.food_short:note="干粮不足，途中分粮可能断供。"
		elif b.need_refill:note="需使用备用灯油，留心余量。"
		elif b.hazards>0:note="已知回路仍有险处，请主动决定如何通过。"
		txt(Vector2(32,y+24),note,16,Color("#bd8c6a") if b.light_short or b.gas_short or b.food_short or b.hazards>0 else IVORY)

func draw_town()->void:
	var r:=Rect2(15,242,screen.x-30,footer_y-252)
	panel(r,Color("#201a13"),Color("#786245"))
	match ui_mode:
		"town":
			draw_texture_rect(location_art.town,Rect2(16,243,screen.x-32,348),false,Color(.85,.85,.82))
			txt(Vector2(28,276),"白芦镇",28,GOLD)
			txt(Vector2(28,615),"结局已记录，可继续探墓与经营。" if world_flags.get("POSTGAME",false) else "雨里的镇街，灯火未熄。",19)
			btn("听瓦斋",Rect2(29,643,232,55))
			btn("补给铺",Rect2(279,643,232,55))
			btn("渡口",Rect2(29,711,232,55))
			btn("公秤棚",Rect2(279,711,232,55))
			if south.eligible(self):btn("南海来信",Rect2(29,519,482,48),"第二卷 · 南海鬼船")
			if registry.EXTRA_PLAY.is_empty():btn("工坊",Rect2(29,583,482,48),"修器工坊 · 装备及工单")
			else:
				btn("工坊",Rect2(29,583,232,48),"修器工坊")
				btn("扩展玩法",Rect2(279,583,232,48))
		"south_port":
			draw_texture_rect(preload("res://assets/south/ninth_bowl.jpg") if south.stage(self)==4 else preload("res://assets/south/port.jpg"),Rect2(16,243,screen.x-32,178),false,Color(.81,.87,.84))
			txt(Vector2(28,280),south.title(self),25,GOLD)
			var y:=450
			for line in south.lines(self):
				txt(Vector2(29,y),str(line),17,IVORY);y+=43
			var next_id:String=south.action(self)
			if next_id!="":btn("南海:"+next_id,Rect2(29,643,482,58),south.label(self))
			else:
				if regions.MAPS.has("T07"):
					if not world_flags.get("V2_DEPARTURE_KIT",false):btn("南海补给",Rect2(29,576,232,52),"领取出航物资 · 一次")
					btn("南海物资",Rect2(279,576,232,52),"渔村装备与同伴")
					btn("进入扩展:T07",Rect2(29,643,232,58),"断桅船冢")
					if regions.MAPS.has("T08"):btn("进入扩展:T08",Rect2(279,643,232,58),"海神祭坛"+("" if regions.available("T08",world_flags) else " · 未解锁"))
					btn("南海航线",Rect2(29,708,232 if south_end.ready(self) else 482,52),"查看南海航线")
					if south_end.ready(self):btn("南海结案",Rect2(279,708,232,52),"南海救援与结案")
				else:txt(Vector2(29,675),"已收录 · 可返回白芦镇整备。",20,GOLD)
		"south_market":
			draw_texture_rect(preload("res://assets/south/port.jpg"),Rect2(16,243,screen.x-32,140),false)
			txt(Vector2(29,280),"九饭渡 · 渔村整备",25,GOLD)
			draw_texture_rect(extra_portraits["luo_xun"],Rect2(28,391,90,90),false)
			txt(Vector2(133,418),"罗汛 · 南海引航员",21,GOLD)
			txt(Vector2(133,446),"缆索护航 · 全队防护",18,IVORY)
			btn("邀请:luo_xun",Rect2(29,490,482,50),"邀请同行" if not party.roster.has("luo_xun") else "罗汛已在队伍")
			btn("买器:south_diving",Rect2(29,552,482,50),"铜皮潜护衣 · 42银 · 减少耗气")
			btn("买器:south_hook",Rect2(29,614,482,50),"船工撬钩 · 39银")
			btn("旧物:south_compass",Rect2(29,676,482,50),"旧船罗盘 · 船东自愿寄售")
		"south_resolution":
			draw_texture_rect(preload("res://assets/south/port.jpg"),Rect2(16,243,screen.x-32,130),false,Color(.75,.85,.82))
			txt(Vector2(29,280),"南海 · 回砂真相",25,GOLD)
			var y:=402
			for line in south_end.state(self).get("truth",[]):
				txt(Vector2(29,y),str(line).left(29),16,IVORY);y+=31
			txt(Vector2(29,510),"平安上岸 %d/4 · 已释放待护送 %d"%[south_end.count(self,"safe"),south_end.count(self,"freed")],18,GOLD)
			if not world_flags.get("V2_RESCUE_READY",false):btn("准备救援",Rect2(29,524,232,49),"领取救援锯与绳")
			btn("进入扩展:T11",Rect2(279,524,232,49),"重访九户阴宅")
			var result:String=str(world_flags.get("V2_ENDING",""))
			if result.is_empty():
				btn("南海结局:V2_G01",Rect2(29,583,482,50),"灯船归岸 · 四人平安")
				btn("南海结局:V2_G02",Rect2(29,640,482,50),"九门见证 · 至少二人、证物全")
				btn("南海结局:V2_G03",Rect2(29,697,482,50),"留门待援 · 保持逃生门")
			else:
				txt(Vector2(29,611),south_end.RESULTS[result].title,25,GOLD)
				txt(Vector2(29,653),str(south_end.RESULTS[result].text).left(28),17,IVORY)
				txt(Vector2(29,685),"昆仑黑陨石已登记 · 可继续游玩",19,GOLD)
		"south_rescue":
			var id:=south_end.site(player)
			var who:Dictionary=south_end.PEOPLE.get(id,{})
			draw_texture_rect(preload("res://assets/south/nine_doors.jpg"),Rect2(16,243,screen.x-32,175),false)
			txt(Vector2(29,280),"等候救援 · "+str(who.get("name","潜水工")),25,GOLD)
			txt(Vector2(29,458),str(who.get("line","")),17,IVORY)
			txt(Vector2(29,500),{"waiting":"仍在等待，你可以解开横木。","freed":"已释放，随队实际返回入口。","safe":"已经平安上岸。"}[south_end.status(self,id)],18,GOLD)
			btn("救援此人",Rect2(29,575,482,58),"使用备好的救援工具")
		"south_door":
			var id:=south_regions.door_id(player)
			var v:Dictionary=south_regions.door_state(region_mech,id)
			var spec:Dictionary=south_regions.DOOR_ECHO.get(id,{})
			draw_texture_rect(preload("res://assets/south/nine_doors.jpg"),Rect2(16,243,screen.x-32,160),false)
			txt(Vector2(29,280),"九户门牌 "+id,25,GOLD)
			txt(Vector2(29,431),"辨声记录 %d/9"%south_regions.door_total(region_mech),20,GOLD)
			txt(Vector2(29,469),str(spec.get("hear","")) if v.heard else "尚未听声。",17,IVORY)
			var knock:String=str(spec.get("knock","")) if v.knocked else "尚未叩门。"
			txt(Vector2(29,507),knock.left(25),17,IVORY)
			if knock.length()>25:txt(Vector2(29,533),knock.substr(25,25),17,IVORY)
			btn("南海门:听声",Rect2(29,563,232,54),"听声")
			btn("南海门:叩门",Rect2(279,563,232,54),"叩门核对")
			if str(v.classified).is_empty():
				btn("南海门:旧声",Rect2(29,631,232,54),"辨为旧回声")
				btn("南海门:活声",Rect2(279,631,232,54),"辨为活人应答")
			else:txt(Vector2(29,666),"门锁已开 · "+("旧回声" if v.classified=="old" else "活人应答"),21,GOLD)
		"south_ferry":
			draw_texture_rect(preload("res://assets/south/port.jpg"),Rect2(16,243,screen.x-32,200),false,Color(.8,.88,.85))
			txt(Vector2(29,280),"九饭渡 · 南海航线",25,GOLD)
			var j:=0
			for id in ["T07","T08","T09","T10","T11","T12"]:
				if not regions.MAPS.has(id):continue
				var d:Dictionary=regions.DESC[id]
				btn("进入扩展:"+id,Rect2(29+(j%2)*250,471+(j/2)*71,232,59),str(d.name).split(" · ")[0]+("" if regions.available(id,world_flags) else " · 未解锁"))
				j+=1
			txt(Vector2(29,722),"旧墓同样从白芦镇渡口返回。",17,GOLD)
		"shop":
			draw_texture_rect(location_art.shop,Rect2(16,243,screen.x-32,205),false)
			txt(Vector2(28,276),"听瓦斋",25,GOLD)
			var i:=0
			for id in shop.CATALOG.keys().slice(shop_page*4,shop_page*4+4):
				var spec:Dictionary=shop.CATALOG[id]
				var status:String={"available":"在架","owned":"已收购","restored":"已修复","sold":"已售"}[shop.goods[id].state]
				btn("旧物:"+id,Rect2(28+(i%2)*250,464+(i/2)*57,232,50),spec.name+" · "+status)
				i+=1
			btn("修补茶杯",Rect2(28,590,232,50),"锔补茶杯 · 18银")
			btn("流水",Rect2(278,590,232,50),"账簿流水")
			btn("旧物档案",Rect2(28,653,482,50),"有主旧物及证物档案")
			btn("复原底片",Rect2(28,713,232,50),"复原失散底片")
			btn("下一页",Rect2(278,713,232,50),"货架 %d/%d"%[shop_page+1,maxi(1,ceili(shop.CATALOG.size()/4.0))])
		"shop_detail":
			var spec:Dictionary=shop.CATALOG[shop_pick]
			txt(Vector2(30,280),spec.name,26,GOLD)
			draw_texture_rect(item_images[shop_pick],Rect2(143,303,254,254),false)
			txt(Vector2(30,583),detail_text.substr(0,23),18)
			if detail_text.length()>23:txt(Vector2(30,609),detail_text.substr(23,23),18)
			txt(Vector2(30,638),"收购%d  修复%d  修好售价%d"%[spec.buy,spec.repair,spec.sale],19,GOLD)
			btn("鉴看",Rect2(30,658,232,50))
			btn("收购",Rect2(278,658,232,50))
			btn("修复",Rect2(30,719,232,50))
			btn("转售",Rect2(278,719,232,50))
		"extensions":
			txt(Vector2(30,280),"扩展玩法 · 独立编号",25,GOLD)
			var j:=0
			for id in registry.EXTRA_PLAY:
				btn("玩法:"+id,Rect2(30,324+j*62,480,54),registry.EXTRA_PLAY[id].label)
				j+=1
		"workshop":
			draw_texture_rect(location_art.workshop,Rect2(15,242,screen.x-30,150),false,Color(.60,.56,.49,.50))
			txt(Vector2(30,280),"修器工坊 · 装备",26,GOLD)
			txt(Vector2(30,326),"银元%d  铜件%d"%[party.silver,party.inventory.scrap],21)
			var id:String=party.selected();var mem:Dictionary=party.members[id]
			txt(Vector2(30,365),party.PEOPLE[id].name+" · 武器+%d 护具+%d"%[mem.weapon_level,mem.body_level],21)
			btn("买铜件",Rect2(30,398,480,48),"修器铜件 · 5银元")
			btn("锻造武器",Rect2(30,458,232,52),"武器强化 +%d→%d"%[mem.weapon_level,mini(3,mem.weapon_level+1)])
			btn("锻造护具",Rect2(278,458,232,52),"护具强化 +%d→%d"%[mem.body_level,mini(3,mem.body_level+1)])
			btn("买器:iron_blade",Rect2(30,521,480,50),"淬火腰刀 · 28银"+("" if world_flags.get("K01",false) else " · 未解锁"))
			btn("买器:bronze_guard",Rect2(30,583,480,50),"铜片护衣 · 32银"+("" if world_flags.get("K03",false) else " · 未解锁"))
			btn("镇上工单",Rect2(30,645,480,50),"街坊修器工单")
		"orders":
			txt(Vector2(30,280),"听瓦斋 · 修器工单",26,GOLD)
			var i:=0
			for id in shop.ORDERS:
				var spec:Dictionary=shop.ORDERS[id]
				btn("工单:"+id,Rect2(30,338+i*91,480,52),spec.name+" · "+("已结" if shop.orders.get(id,false) else "%d铜件/%d银报酬"%[spec.copper,spec.pay]))
				txt(Vector2(35,406+i*91),"工料另计："+str(spec.cost)+"银元",16)
				i+=1
		"supplies":
			draw_texture_rect(location_art.supplies,Rect2(16,243,screen.x-32,280),false)
			txt(Vector2(28,276),"街角补给铺",25,GOLD)
			txt(Vector2(28,550),"银元%d · 行囊%d/%d"%[party.silver,party.weight(),party.capacity()],20)
			btn("买干粮",Rect2(28,578,232,52),"干粮 · 3银元")
			btn("买灯油",Rect2(278,578,232,52),"灯油 · 8银元")
			btn("买绷带",Rect2(28,647,232,52),"绷带 · 5银元")
			btn("休整",Rect2(278,647,232,52),"休整 · 10银元")
			if party.jar_location=="bag":btn("罐换油粮",Rect2(28,716,482,51),"青花罐换两瓶油、四份粮")
		"ferry":
			draw_texture_rect(location_art.ferry,Rect2(16,243,screen.x-32,200),false)
			txt(Vector2(28,276),"渡口 · 启程",25,GOLD)
			txt(Vector2(28,471),"选择可抵达的墓区",20)
			var options=[["T01","进入沉灯浦","沉灯浦"],["T02","进入乌牙关","乌牙关"],["T03","进入药谷","万蛇墓"],["T04","进入镜山","镜中迷宫"],["T05","进入绝梁祠","悬空神殿"],["T01_REVISIT","进入检修内廊","检修内廊"],["T06","进入帝陵","长生帝陵"]]
			var named:Array=["T01","T02","T03","T04","T05","T01_REVISIT","T06"]
			for id in regions.MAPS:
				if not named.has(id):options.append([id,"进入扩展:"+id,regions.DESC[id].name])
			var selected_page:Array=options.slice(ferry_page*7,ferry_page*7+7)
			for i in range(selected_page.size()):
				var o:Array=selected_page[i]
				btn(o[1],Rect2(28+(i%2)*250,494+(i/2)*61,232,52),o[2]+("" if regions.available(o[0],world_flags) else " · 未解锁"))
			if options.size()>7:btn("墓区翻页",Rect2(278,677,232,52),"更多墓区")
			txt(Vector2(29,772),"墓中物资有限，请先整备。",17,GOLD)
		"ledger":
			txt(Vector2(30,280),"听瓦斋 · 账簿",26,GOLD)
			var recent:Array=shop.ledger.slice(maxi(0,shop.ledger.size()-10))
			var i:=0
			for entry in recent:
				txt(Vector2(30,325+i*40),entry.label.substr(0,17),18)
				txt(Vector2(430,325+i*40),("+" if entry.delta>0 else "")+str(entry.delta),19,GOLD)
				i+=1
		"relic":
			txt(Vector2(30,280),"有主旧物 · 不可出售",25,GOLD)
			txt(Vector2(30,328),"证物 K / E 单独封存，绝不计价。",19)
			var i:=0
			var ids:Array=relics.keys();ids.sort()
			for rid in ids.slice(relic_page*6,relic_page*6+6):
				btn("旧录:"+rid,Rect2(30,365+i*58,480,50),rid+" · "+str(relics[rid].name))
				i+=1
			if relics.is_empty():txt(Vector2(30,384),"暂未收录有主旧物。",20)
			elif relics.size()>6:btn("旧物翻页",Rect2(30,725,480,42),"档案 %d/%d"%[relic_page+1,ceili(relics.size()/6.0)])
		"relic_detail":
			if not relics.has(relic_pick):return
			var obj:Dictionary=relics[relic_pick]
			txt(Vector2(30,280),relic_pick+" · "+obj.name,25,GOLD)
			txt(Vector2(30,328),"归属："+obj.ownership,18)
			txt(Vector2(30,372),obj.condition,19,GOLD)
			if item_images.has(relic_pick):draw_texture_rect(item_images[relic_pick],Rect2(172,384,196,196),false)
			btn("保留原痕",Rect2(30,580,480,50))
			btn("展出原痕",Rect2(30,643,480,50))
			btn("交乡约所",Rect2(30,706,480,50))
		"hearing":
			draw_texture_rect(location_art.hearing,Rect2(16,243,screen.x-32,204),false)
			txt(Vector2(28,276),"听案桌 · 四种决定",25,GOLD)
			txt(Vector2(28,479),"三轨对齐：不是命令替你决定。",19)
			btn("毁掉总鼓",Rect2(28,510,482,50),"河上无声 · 毁掉总鼓")
			btn("私下归还",Rect2(28,570,482,50),"给你留座 · 私下归还")
			btn("公开听案",Rect2(28,630,482,50),"白芦新榜 · 公开证据")
			btn("强行公演",Rect2(28,690,482,50),"满堂应到 · 强行公演")
		"forced_warning":
			txt(Vector2(34,283),"警告：未经本人同意",26,Color("#dc9b6d"))
			txt(Vector2(34,330),"乔苇拒绝公开重演，这不是她的同意。",18)
			txt(Vector2(34,374),"强演将涉及："+("、".join(hearing.warning(world_flags))),18)
			txt(Vector2(34,414),"他们将分别保有异议与申诉记录。",18)
			btn("坚持重接",Rect2(30,500,480,54))
			btn("放弃强演",Rect2(30,575,480,54))
		"forced_confirm":
			txt(Vector2(34,283),"最后确认",27,Color("#d29b76"))
			txt(Vector2(34,334),"会强迫现场人员重复旧动作。",20)
			txt(Vector2(34,378),"旧榜可能改刻，但侵害同样被记录。",18)
			btn("强演确认",Rect2(30,460,480,56))
			btn("放弃强演",Rect2(30,535,480,56))
		"public_hearing":
			draw_texture_rect(location_art.town,Rect2(16,243,screen.x-32,210),false)
			txt(Vector2(28,276),"白芦公秤棚",25,GOLD)
			btn("先拉贺满仓",Rect2(28,470,482,54),"照顾贺满仓 · 本人补名册")
			btn("询问林厚",Rect2(28,535,482,54),"请林厚看证据并自愿决定")
			if hearing.pending_public:
				btn("木手演示",Rect2(28,600,482,54),"十二木手演示公共证据")
			if hearing.result!="":btn("查看结局",Rect2(28,665,482,54))
		"ending":
			if hearing.result=="":return
			draw_texture_rect(location_art.hearing,Rect2(16,243,screen.x-32,178),false)
			txt(Vector2(30,283),hearing.RESULTS[hearing.result].name,30,GOLD)
			var story:String=hearing.RESULTS[hearing.result].text
			for i in range(0,story.length(),23):txt(Vector2(30,450+(i/23)*29),story.substr(i,23),18)
			for i in range(hearing.independent.size()):txt(Vector2(30,575+i*36),hearing.independent[i],18,GOLD)
			if hearing.result=="G04":
				txt(Vector2(30,649),"异议："+("、".join(hearing.affected)),18)
			btn("回到城镇",Rect2(28,712,482,54))

func payload()->Dictionary:
	var cells:Array=[]
	for c in visited:cells.append([c.x,c.y])
	return {"player":[player.x,player.y],"visited":cells,"gate":gate_open,"coffin":coffin_open,"trap":trap_seen,"evidence":evidence,"resolved":resolved.duplicate(true),"flags":world_flags.duplicate(true),"relics":relics.duplicate(true),"choices":route_choices.duplicate(true),"front":front_level,"back":back_level,"oxygen":oxygen,"platform":platform_ready,"check_valve":check_valve,"party":party.snapshot(),"surface":surface,"shop":shop.snapshot(),"region_id":region_id,"region_states":region_states.duplicate(true),"region_mech":region_mech.duplicate(true),"hearing":hearing.snapshot(),"extension_records":extension_records.duplicate(true)}

func save_progress(force:bool=false)->bool:
	if qa and not force:return false
	if ui_mode in ["battle","sluice_duel","title","new_confirm"]:return false
	save_result=saves.write(save_path,payload())
	return save_result

func load_progress()->bool:
	var data:Dictionary=saves.read(save_path)
	if data.is_empty() or not data.get("party") is Dictionary:return false
	if not data.get("player") is Array or data.player.size()!=2:return false
	var c:=Vector2i(int(data.player[0]),int(data.player[1]))
	var saved_id:String=str(data.get("region_id","T01"))
	if saved_id!="T01" and not regions.MAPS.has(saved_id):return false
	region_id=saved_id
	region_states=data.get("region_states",{}).duplicate(true) if data.get("region_states") is Dictionary else {}
	region_mech=data.get("region_mech",regions.initial()).duplicate(true) if data.get("region_mech") is Dictionary else regions.initial()
	if cell(c)=="#":return false
	if not party.restore(data.party):return false
	gate_open=bool(data.get("gate",false));coffin_open=bool(data.get("coffin",false));trap_seen=bool(data.get("trap",false));evidence=bool(data.get("evidence",false))
	resolved=data.get("resolved",{}).duplicate(true) if data.get("resolved") is Dictionary else {}
	world_flags=data.get("flags",{}).duplicate(true) if data.get("flags") is Dictionary else {}
	relics=data.get("relics",{}).duplicate(true) if data.get("relics") is Dictionary else {}
	route_choices=data.get("choices",{}).duplicate(true) if data.get("choices") is Dictionary else {}
	front_level=clampi(int(data.get("front",2)),0,2);back_level=clampi(int(data.get("back",0)),0,2);oxygen=clampi(int(data.get("oxygen",100)),0,100)
	platform_ready=bool(data.get("platform",false));check_valve=bool(data.get("check_valve",false))
	if not accessible(c):c=entry_point()
	player=c;visited.clear()
	if data.get("visited") is Array:
		for v in data.visited:
			if v is Array and v.size()==2:
				var p:=Vector2i(int(v[0]),int(v[1]))
				if p.x>=0 and p.x<map_width() and p.y>=0 and p.y<map_height():visited[p]=true
	surface="town" if str(data.get("surface","tomb"))=="town" else "tomb"
	if data.get("shop") is Dictionary:shop.restore(data.shop)
	if data.get("hearing") is Dictionary:hearing.restore(data.hearing)
	extension_records=data.get("extension_records",{}).duplicate(true) if data.get("extension_records") is Dictionary else {}
	reveal();ui_mode="town" if surface=="town" else "map";message="继续上次的探索记录。"
	return true

```

## `project/main.tscn`

```ini
[gd_scene load_steps=2 format=3]
[ext_resource type="Script" path="res://lantern_view.gd" id="1"]
[node name="Expedition" type="Node2D"]
script = ExtResource("1")

```

## `project/mobile_layout.gd`

```gdscript
extends RefCounted
class_name LanternMobileLayout
## Computes a uniform content transform from physical safe area to logical portrait viewport.
static func fit(logical:Vector2,physical:Vector2,safe:Rect2)->Dictionary:
	if logical.x<=0. or logical.y<=0. or physical.x<=0. or physical.y<=0.:return {"scale":1.,"offset":Vector2.ZERO}
	var bound:=safe.intersection(Rect2(Vector2.ZERO,physical))
	if bound.size.x<=0. or bound.size.y<=0.:return {"scale":1.,"offset":Vector2.ZERO}
	var logical_safe:=Rect2(bound.position/physical*logical,bound.size/physical*logical)
	var ratio:=minf(logical_safe.size.x/logical.x,logical_safe.size.y/logical.y)
	return {"scale":ratio,"offset":logical_safe.get_center()-logical*ratio*.5}
static func candidates(player:Vector2i,anchor:Vector2,view:Rect2,tile:float,w:int,h:int)->Array[Vector2i]:
	var result:Array[Vector2i]=[]
	var a:Vector2=(view.position-anchor)/tile-Vector2.ONE
	var b:Vector2=(view.end-anchor)/tile+Vector2.ONE
	for y in range(maxi(0,player.y+floori(a.y)),mini(h-1,player.y+ceili(b.y))+1):
		for x in range(maxi(0,player.x+floori(a.x)),mini(w-1,player.x+ceili(b.x))+1):
			result.append(Vector2i(x,y))
	return result

```

## `project/party.gd`

```gdscript
extends RefCounted
class_name ExpeditionParty

static var PEOPLE:Dictionary={
	"shen":{"name":"沈砚","profession":"修复师","max_hp":100,"max_stamina":100,"attack":22,"guard":6,"carry":20,"skill":"辨纹"},
	"qiao":{"name":"乔苇","profession":"掌舵人","max_hp":92,"max_stamina":110,"attack":17,"guard":8,"carry":17,"skill":"辨水"},
	"wen":{"name":"温绫","profession":"照相师","max_hp":82,"max_stamina":95,"attack":15,"guard":5,"carry":11,"skill":"定光"},
	"sang":{"name":"桑照","profession":"送药人","max_hp":90,"max_stamina":100,"attack":14,"guard":7,"carry":14,"skill":"止伤"}
}
static var EQUIPMENT:Dictionary={
	"short_blade":{"name":"旧短刀","slot":"weapon","weight":2,"attack":5,"guard":0},
	"bamboo_pole":{"name":"竹撑篙","slot":"weapon","weight":2,"attack":3,"guard":1},
	"cloth_coat":{"name":"粗布外衣","slot":"body","weight":1,"attack":0,"guard":2},
	"leather_coat":{"name":"旧皮护具","slot":"body","weight":2,"attack":0,"guard":5},
	"iron_blade":{"name":"淬火腰刀","slot":"weapon","weight":3,"attack":10,"guard":0,"price":28},
	"bronze_guard":{"name":"铜片护衣","slot":"body","weight":3,"attack":0,"guard":9,"price":32}
}
static var GOODS:Dictionary={
	"food":{"name":"干粮","price":3,"weight":1},
	"oil":{"name":"灯油","price":8,"weight":2},
	"bandage":{"name":"绷带","price":5,"weight":1},
	"scrap":{"name":"修器铜件","price":5,"weight":1}
}
const JAR_WEIGHT:=10
var jar_location:="vault"
var stored_rice:=0
var town_rice:=0
var roster:Array[String]=["shen","qiao"]
var members:Dictionary={}
var inventory:Dictionary={"food":16,"oil":2,"bandage":2,"scrap":0}
var stock:Dictionary={"short_blade":1,"bamboo_pole":1,"cloth_coat":2,"leather_coat":1,"iron_blade":0,"bronze_guard":0}
var stock_levels:Dictionary={}
var silver:int=72
var lamp:int=80
var steps:int=0
var satiety:int=100
var evidence:Dictionary={}
var invitations:Dictionary={}
var active_index:int=0
var last_notice:String=""
func _init()->void:
	for id in PEOPLE:
		var p:Dictionary=PEOPLE[id]
		members[id]={"hp":p.max_hp,"stamina":p.max_stamina,"wound":0,"weapon":"","body":"","weapon_level":0,"body_level":0}
	equip("shen","short_blade")
	equip("shen","cloth_coat")
	equip("qiao","bamboo_pole")
	equip("qiao","cloth_coat")
func selected()->String:
	return roster[clampi(active_index,0,roster.size()-1)]
func capacity()->int:
	var cap:=0
	for id in roster:cap+=int(PEOPLE[id].carry)
	return cap
func weight()->int:
	var n:=JAR_WEIGHT if jar_location=="bag" else 0
	for id in inventory:n+=int(inventory[id])*int(GOODS[id].weight)
	for id in stock:n+=int(stock[id])*int(EQUIPMENT[id].weight)
	# Equipped gear is carried by the expedition too, no weight exploit.
	for id in roster:
		for slot in ["weapon","body"]:
			var eq:String=members[id][slot]
			if not eq.is_empty():n+=int(EQUIPMENT[eq].weight)
	return n
func stat(id:String,which:String)->int:
	var n:=int(PEOPLE[id].get(which,0))
	for slot in ["weapon","body"]:
		var gear:String=members[id][slot]
		if not gear.is_empty():
			n+=int(EQUIPMENT[gear].get(which,0))
			if slot=="weapon" and which=="attack":n+=int(members[id].get("weapon_level",0))*3
			if slot=="body" and which=="guard":n+=int(members[id].get("body_level",0))*2
	return n
func level_list(item:String)->Array:
	var levels:Array=stock_levels.get(item,[]).duplicate()
	while levels.size()<int(stock.get(item,0)):levels.append(0)
	if levels.size()>int(stock.get(item,0)):levels.resize(int(stock.get(item,0)))
	return levels
func equip(id:String,item:String)->bool:
	if not roster.has(id) or not EQUIPMENT.has(item) or int(stock.get(item,0))<=0:return false
	var slot:String=EQUIPMENT[item].slot
	var old:String=members[id][slot]
	if old==item:return false
	var levels:=level_list(item);levels.sort()
	var tier:int=int(levels.pop_back())
	stock[item]-=1;stock_levels[item]=levels
	if not old.is_empty():
		var old_list:=level_list(old);old_list.append(int(members[id].get(slot+"_level",0)))
		stock[old]=int(stock.get(old,0))+1;stock_levels[old]=old_list
	members[id][slot]=item;members[id][slot+"_level"]=tier
	return true
func unequip(id:String,slot:String)->bool:
	if not roster.has(id) or not slot in ["weapon","body"]:return false
	var item:String=members[id][slot]
	if item.is_empty():return false
	var levels:=level_list(item);levels.append(int(members[id].get(slot+"_level",0)))
	members[id][slot]="";members[id][slot+"_level"]=0;stock[item]=int(stock.get(item,0))+1;stock_levels[item]=levels
	return true
func improve(id:String,slot:String,in_town:bool)->bool:
	if not in_town or not roster.has(id) or slot not in ["weapon","body"] or members[id][slot]=="":return false
	var tier:int=int(members[id].get(slot+"_level",0))
	if tier>=3:return false
	var copper:int=1+tier;var cost:int=6+4*tier
	if silver<cost or int(inventory.scrap)<copper:return false
	silver-=cost;inventory.scrap-=copper;members[id][slot+"_level"]=tier+1
	return true
func buy_gear(item:String,in_town:bool,unlocked:bool)->bool:
	if not in_town or not unlocked or not EQUIPMENT.has(item) or not EQUIPMENT[item].has("price"):return false
	var spec:Dictionary=EQUIPMENT[item]
	if silver<int(spec.price) or weight()+int(spec.weight)>capacity():return false
	var levels:=level_list(item);levels.append(0);stock[item]=int(stock.get(item,0))+1;stock_levels[item]=levels;silver-=int(spec.price)
	return true
func ensure_member(id:String)->bool:
	if not PEOPLE.has(id):return false
	if not members.has(id):
		var spec:Dictionary=PEOPLE[id]
		members[id]={"hp":spec.max_hp,"stamina":spec.max_stamina,"wound":0,"weapon":"","body":"","weapon_level":0,"body_level":0}
	return true
func invite(id:String,at_camp:bool)->bool:
	if not at_camp or not PEOPLE.has(id) or roster.has(id) or roster.size()>=4:return false
	if not invitations.get(id,false) or not ensure_member(id):return false
	roster.append(id);return true
func dismiss(id:String,at_camp:bool)->bool:
	if not at_camp or not roster.has(id) or id=="shen":return false
	if weight()>capacity()-int(PEOPLE[id].carry):return false
	invitations[id]=true
	for slot in ["weapon","body"]:unequip(id,slot)
	roster.erase(id)
	active_index=clampi(active_index,0,roster.size()-1)
	return true
func buy(id:String,at_camp:bool)->bool:
	if not at_camp or not GOODS.has(id):return false
	var spec:Dictionary=GOODS[id]
	if silver<int(spec.price) or weight()+int(spec.weight)>capacity():return false
	silver-=int(spec.price);inventory[id]=int(inventory.get(id,0))+1;return true
func rest(at_camp:bool)->bool:
	if not at_camp or silver<10:return false
	var need:=false
	for id in roster:
		var m:Dictionary=members[id]
		if m.hp<PEOPLE[id].max_hp or m.stamina<PEOPLE[id].max_stamina or m.wound>0:need=true
	if not need:return false
	silver-=10
	for id in roster:
		members[id].hp=int(PEOPLE[id].max_hp);members[id].stamina=int(PEOPLE[id].max_stamina);members[id].wound=0
	return true
func use_food(id:String)->bool:
	if not roster.has(id) or inventory.food<=0 or (members[id].stamina>=PEOPLE[id].max_stamina and satiety>=100):last_notice="未消耗干粮";return false
	inventory.food-=1;members[id].stamina=mini(PEOPLE[id].max_stamina,members[id].stamina+24);satiety=mini(100,satiety+25);last_notice="吃粮 -1份";return true
func use_bandage(id:String)->bool:
	if not roster.has(id) or inventory.bandage<=0:return false
	if members[id].hp>=PEOPLE[id].max_hp and members[id].wound==0:return false
	inventory.bandage-=1;members[id].hp=mini(PEOPLE[id].max_hp,members[id].hp+25);members[id].wound=maxi(0,members[id].wound-1);return true
func use_oil()->bool:
	if inventory.oil<=0 or lamp>=80:return false
	inventory.oil-=1;lamp=mini(80,lamp+24);return true
func add_loot(id:String,qty:int)->int:
	if not GOODS.has(id) or qty<=0:return 0
	var actual:=mini(qty,maxi(0,capacity()-weight())/int(GOODS[id].weight))
	inventory[id]=int(inventory.get(id,0))+actual
	return actual
func walk(water:bool)->bool:
	if lamp<=0:return false
	last_notice=""
	lamp-=1;steps+=1;satiety=maxi(0,satiety-2)
	for id in roster:
		var fatigue:=1+(1 if water and not roster.has("qiao") else 0)
		members[id].stamina=maxi(0,members[id].stamina-fatigue)
		if members[id].stamina==0 and members[id].hp>0:
			members[id].hp=maxi(1,members[id].hp-2)
	if steps%10==0:
		if inventory.food>=roster.size():
			inventory.food-=roster.size();satiety=mini(100,satiety+20);last_notice="自动分粮 -%d份"%roster.size()
			for id in roster:members[id].stamina=mini(PEOPLE[id].max_stamina,members[id].stamina+4)
		else:
			last_notice="分粮不足 -%d/%d份"%[inventory.food,roster.size()]
			inventory.food=0
			for id in roster:members[id].stamina=maxi(0,members[id].stamina-(8 if satiety==0 else 6))
	return true
func hurt(id:String,damage:int,wound:bool=false)->int:
	if not roster.has(id):return 0
	var actual:=maxi(1,damage-stat(id,"guard"))
	members[id].hp=maxi(1,members[id].hp-actual)
	if wound:members[id].wound=mini(3,members[id].wound+1)
	return actual

func snapshot()->Dictionary:
	return {"jar":jar_location,"stored_rice":stored_rice,"town_rice":town_rice,"roster":roster.duplicate(),"members":members.duplicate(true),"inventory":inventory.duplicate(true),"stock":stock.duplicate(true),"stock_levels":stock_levels.duplicate(true),"silver":silver,"lamp":lamp,"steps":steps,"satiety":satiety,"evidence":evidence.duplicate(true),"invitations":invitations.duplicate(true),"active":active_index}
func restore(data:Dictionary)->bool:
	if not data.get("roster",null) is Array or not data.get("members",null) is Dictionary:return false
	var nr:Array[String]=[]
	for id in data.roster:
		if not PEOPLE.has(id) or nr.has(id):return false
		nr.append(id)
	if not nr.has("shen") or nr.size()>4:return false
	var nm:Dictionary={}
	var equipped:Dictionary={}
	for id in PEOPLE:
		var m=data.members.get(id,null)
		if not m is Dictionary:
			if nr.has(id):return false
			m={"hp":PEOPLE[id].max_hp,"stamina":PEOPLE[id].max_stamina,"wound":0,"weapon":"","body":""}
		var weapon:String=str(m.get("weapon",""))
		var body:String=str(m.get("body",""))
		if weapon!="" and (not EQUIPMENT.has(weapon) or EQUIPMENT[weapon].slot!="weapon"):return false
		if body!="" and (not EQUIPMENT.has(body) or EQUIPMENT[body].slot!="body"):return false
		if not nr.has(id) and (weapon!="" or body!=""): return false
		for item in [weapon,body]:
			if item!="":equipped[item]=int(equipped.get(item,0))+1
		nm[id]={"hp":clampi(int(m.get("hp",0)),0,PEOPLE[id].max_hp),"stamina":clampi(int(m.get("stamina",0)),0,PEOPLE[id].max_stamina),"wound":clampi(int(m.get("wound",0)),0,3),"weapon":weapon,"body":body,"weapon_level":clampi(int(m.get("weapon_level",0)),0,3) if weapon!="" else 0,"body_level":clampi(int(m.get("body_level",0)),0,3) if body!="" else 0}
	var ni:Dictionary={}
	var ns:Dictionary={}
	if not data.get("inventory",null) is Dictionary or not data.get("stock",null) is Dictionary:return false
	for id in GOODS:ni[id]=clampi(int(data.inventory.get(id,0)),0,999)
	for id in EQUIPMENT:ns[id]=clampi(int(data.stock.get(id,0)),0,999)
	jar_location=str(data.get("jar","vault"))
	if jar_location not in ["vault","bag","traded"]:jar_location="vault"
	stored_rice=clampi(int(data.get("stored_rice",0)),0,9999)
	town_rice=clampi(int(data.get("town_rice",0)),0,9999)
	roster=nr;members=nm;inventory=ni;stock=ns
	stock_levels.clear()
	var saved_levels=data.get("stock_levels",{})
	if saved_levels is Dictionary:
		for item in EQUIPMENT:
			var levels=saved_levels.get(item,[])
			if levels is Array:
				var valid:Array=[]
				for lv in levels.slice(0,int(stock.get(item,0))):valid.append(clampi(int(lv),0,3))
				stock_levels[item]=valid
	silver=clampi(int(data.get("silver",0)),0,999999)
	lamp=clampi(int(data.get("lamp",0)),0,80)
	steps=maxi(0,int(data.get("steps",0)))
	satiety=clampi(int(data.get("satiety",100)),0,100)
	evidence=data.get("evidence",{}).duplicate(true) if data.get("evidence") is Dictionary else {}
	invitations=data.get("invitations",{}).duplicate(true) if data.get("invitations") is Dictionary else {}
	active_index=clampi(int(data.get("active",0)),0,roster.size()-1)
	return true

```

## `project/project.godot`

```ini
config_version=5
[application]
config/name="盗墓笔录·第十三声"
config/icon="res://assets/ui/icon.png"
boot_splash/image="res://assets/ui/cover.png"
boot_splash/bg_color=Color(0.03,0.025,0.02,1)
config/version="2.3.2-lantern"
config/use_custom_user_dir=true
config/custom_user_dir_name="DMB_Lantern_208"
run/max_fps=60
run/main_scene="res://main.tscn"
config/features=PackedStringArray("4.8","GL Compatibility")
config/quit_on_go_back=false
[display]
window/size/viewport_width=540
window/size/viewport_height=960
window/size/window_width_override=540
window/size/window_height_override=960
window/stretch/mode="canvas_items"
window/stretch/aspect="expand"
window/handheld/orientation=1
[rendering]
renderer/rendering_method="gl_compatibility"
renderer/rendering_method.mobile="gl_compatibility"
textures/vram_compression/import_etc2_astc=true
textures/default_filters/use_nearest_mipmap_filter=false
environment/defaults/default_clear_color=Color(0.028,0.024,0.02,1)
[input_devices]
pointing/emulate_mouse_from_touch=false
[autoload]
TombAudio="*res://dmb_sfx/tomb_audio.gd"

```

## `project/regions.gd`

```gdscript
extends RefCounted
class_name TombRegions
static var MAPS:Dictionary={
	"T02":[
		"###############",
		"###.....#######",
		"###.K.O.#######",
		"###..D..#######",
		"#####.#########",
		"##..E...Q.....#",
		"##......#.....#",
		"#####G#########",
		"###.....#.....#",
		"###..V..#..R..#",
		"###...........#",
		"###..B..#.....#",
		"#####.#####.###",
		"###.A.....F.###",
		"###.......M.###",
		"###....S....###",
		"###############"
	],
	"T03":[
		"###############",
		"####...K...####",
		"####...O...####",
		"####.......####",
		"####....D..####",
		"##..E.....Q...#",
		"##............#",
		"#######G#######",
		"###....~....###",
		"###..F.~..R.###",
		"###....~....###",
		"####....B.#####",
		"####.....M.####",
		"###..V..A...###",
		"###.........###",
		"###....S....###",
		"###############"
	],
	"T04":[
		"###############",
		"###.........###",
		"###.O...K...###",
		"#####...#######",
		"#####..D#######",
		"##.E.....Q....#",
		"##............#",
		"######G########",
		"###...~...#####",
		"###.F.~.R.#####",
		"###...~...#####",
		"####B.....#####",
		"####.......####",
		"###..V..A...###",
		"###.M.......###",
		"###....S....###",
		"###############"
	],
	"T05":[
		"###############",
		"###....K....###",
		"###....O....###",
		"###.........###",
		"###.D.......###",
		"##..E.....Q...#",
		"#######.#######",
		"######~G~######",
		"###....~....###",
		"###..F.~..R.###",
		"###....~....###",
		"###......B..###",
		"#####.M.#######",
		"###..V..A...###",
		"###.........###",
		"###....S....###",
		"###############"
	],
	"T01_REVISIT":[
		"###############",
		"###....K....###",
		"###....R....###",
		"#####...#######",
		"###..F.V....###",
		"###.........###",
		"#######.#######",
		"#######G#######",
		"###....~....###",
		"###.........###",
		"###..A......###",
		"###.........###",
		"#####...#######",
		"###.........###",
		"###.........###",
		"###....S....###",
		"###############"
	],
	"T06":[
		"###############",
		"###.O..K..J.###",
		"###.X..Y..Z.###",
		"###......D..###",
		"###...I.L...###",
		"##..E.....Q...#",
		"#######.#######",
		"#######G#######",
		"###.........###",
		"###..F.~..R.###",
		"###....~....###",
		"###.......B.###",
		"#####...#######",
		"###..V..A.M.###",
		"###.........###",
		"###....S....###",
		"###############"
	]
}
static var DESC:Dictionary={
	"T02":{"name":"乌牙关 · 机关古城","mini":"city_mini","guardian":"city_guard","mob":"city_mob","k":"K02","e":"E02","o":"O02","relic":"九户门牌匣","owner":"乌牙关铸工城旧工簿","mechanic":"中轴移街","theme":Color(1.04,.86,.69),"mini_prompt":"双钳巡尺沿尺轨夹取超线物件。","guardian_prompt":"负城将举楼换街，先锁配重。","mini_alt":"引钳夹绳","guard_alt":"卸重停机","clue":"核对调运联与街面框距。"},
	"T03":{"name":"南岸药谷 · 万蛇墓","mini":"snake_mini","guardian":"snake_guard","mob":"snake_mob","k":"K03","e":"E03","o":"O03","relic":"两姓药铃","owner":"药谷医官葬洞药柜","mechanic":"移暖通风","theme":Color(.69,.91,.73),"mini_prompt":"挂壁婆只袭击跨越巢线的人。","guardian_prompt":"千鳞母守着恒温水槽和幼蛇。","mini_alt":"解尾网","guard_alt":"引蛇迁巢","clue":"核对试书，归还获准保留的遗声。"},
	"T04":{"name":"镜山 · 回面台","mini":"mirror_mini","guardian":"mirror_guard","mob":"mirror_mob","k":"K04","e":"E04","o":"O04","relic":"背脸镜","owner":"闻白衣冠匣","mechanic":"辨影校镜","theme":Color(.73,.86,1.05),"mini_prompt":"滴水穿过假影，却会偏离活人的肩。","guardian_prompt":"镜背剪臂与正面的假影并不同步。","mini_alt":"揭穿放行","guard_alt":"校框锁臂","clue":"宽边玻璃片记录被裁去的门轮。"},
	"T05":{"name":"双阙峡 · 绝梁祠","mini":"bridge_mini","guardian":"bridge_guard","mob":"bridge_mob","k":"NORTH_STOPPED","e":"E05","o":"O05","relic":"定风鞋","owner":"温迟及守桥人","mechanic":"风载配重","theme":Color(.78,.84,.89),"mini_prompt":"修桥偶沿最受力的索移动。","guardian_prompt":"假鞋不随风晃动，可取下露出鼓轴。","mini_alt":"摆锤锁索","guard_alt":"取鞋止鼓","clue":"运费册核对陆衡同意拖驳的初签。"},
	"T01_REVISIT":{"name":"沉灯浦 · 检修内廊","mini":"","guardian":"","mob":"","k":"K05","e":"","o":"","relic":"","owner":"","mechanic":"检修龛泄压","theme":Color(.70,.86,.94),"mini_prompt":"","guardian_prompt":"","mini_alt":"","guard_alt":"","clue":"两条旧缆和真实母筒。"},
	"T06":{"name":"长生帝陵 · 听案堂","mini":"imperial_mini","guardian":"imperial_guard","mob":"imperial_mob","k":"K06","e":"E06","o":"O06","relic":"无字玉玺","owner":"帝陵旧朝可换铜印板","mechanic":"号令与铁响","theme":Color(1.06,.78,.60),"mini_prompt":"补名吏向空凳盖印，铜偶依旧例护送名簿。","guardian_prompt":"按退拍尺错开重锤，辨认真实命令。","mini_alt":"拆印床","guard_alt":"锁冠销","clue":"拓录三份不同日期原件。"}
}
static var EXTENSION_RULES:Dictionary={}
static func available(id:String,flags:Dictionary)->bool:
	if id=="T01":return true
	if id in ["T02","T03"]:return bool(flags.get("K01",false))
	if id=="T04":return bool(flags.get("K02",false)) and bool(flags.get("K03",false)) and bool(flags.get("PHOTO_READY",false))
	if id=="T05":return bool(flags.get("K04",false))
	if id=="T01_REVISIT":return bool(flags.get("NORTH_STOPPED",false))
	if id=="T06":return bool(flags.get("K05",false)) and bool(flags.get("INNER_GALLERY",false))
	if DESC.has(id) and DESC[id].has("requires"):
		for key in DESC[id].requires:
			if not bool(flags.get(key,false)):return false
		return true
	return false
static func enemy(id:String,code:String)->String:
	if id=="T01":return {"M":"m","B":"pole","D":"lamp"}.get(code,"")
	return str(DESC[id].get({"M":"mob","B":"mini","D":"guardian"}.get(code,""),""))
static func initial()->Dictionary:
	return {"clues":{},"position":0,"heat":false,"vent":false,"q":false,"e":false}
static func inspect(id:String,tile:String,state:Dictionary)->String:
	if EXTENSION_RULES.has(id) and EXTENSION_RULES[id].get("inspect") is Callable:return str(EXTENSION_RULES[id].inspect.call(tile,state))
	var clues:Dictionary=state.clues
	if id=="T02":
		match tile:
			"A":clues.A=true;return "药铺铜铃：通风井方向。"
			"F":clues.F=true;return "面铺白粉显出刚移动的地缝。"
			"R":clues.R=true;return "染坊红绳通向升降房。"
			"Q":state.q=true;return "辨认钟楼配重槽，可以卸重。"
			"V":state.position=posmod(int(state.position)+1,3);return "内街换位，第%d格，可再次转动。"%state.position
	elif id=="T03":
		match tile:
			"A":clues.A=true;return "蜡滴朝暖盘倾斜，吊穗显示风向。"
			"V":
				if not clues.get("A",false):return "先观察蜡滴和吊穗，避免错误降温。"
				state.heat=true;return "把暖盘移向温洞，蛇群离开药柜。"
			"F":
				if not state.heat:return "风道温差仍不稳定，先移暖盘。"
				state.vent=true;return "白穗休息处打开低位风道。"
			"R":clues.R=true;return "看清挂壁婆尾部旧网的结扣。"
			"Q":state.q=true;return "分出第二条暖路，幼蛇可以迁巢。"
	elif id=="T04":
		match tile:
			"A":clues.A=true;return "反写山门匾与复原底片一致。"
			"F":clues.F=true;return "熏黑镜只照当下，亮镜保留旧影。"
			"R":clues.R=true;return "滴水在真人肩上偏折，假影不挡水。"
			"V":state.position=posmod(int(state.position)+1,3);return "移动灯罩，光束第%d框。"%state.position
			"Q":state.q=true;return "三面镜同时露出缺口，确认真实剪臂轴。"
	elif id=="T05":
		match tile:
			"A":clues.A=true;return "根据风旗和倒悬铜坠判断承压侧。"
			"R":clues.R=true;return "松外索、紧内索，摆锤对准检修架。"
			"F":
				if not state.heat:return "桥头行李未配平，先分配载荷。"
				state.vent=true;return "两端压平，内桥已稳住。"
			"Q":state.q=true;return "找出从不晃动的假鞋，露出力鼓轴。"
	elif id=="T06":
		match tile:
			"A":clues.A=true;return "十二只空凳，工位与人名不能混同。"
			"V":
				if not clues.get("A",false):return "先观察十二空凳的编号。"
				state.heat=true;return "拆开工牌与印床，空印落在废纸上。"
			"F":state.vent=true;return "两份遗诏日期冲突，开听案堂石门。"
			"R":clues.R=true;return "退拍尺错开重锤，记录板缝真实役偶。"
			"Q":state.q=true;return "母筒接外圈声轮，锁定礼冠传动销。"
	return "此处无机关。"
static func gate(id:String,state:Dictionary)->bool:
	if EXTENSION_RULES.has(id) and EXTENSION_RULES[id].get("gate") is Callable:return bool(EXTENSION_RULES[id].gate.call(state))
	var c:Dictionary=state.clues
	if id=="T02":return bool(c.get("A",false)) and bool(c.get("F",false)) and bool(c.get("R",false)) and int(state.position)==2
	if id=="T04":return bool(c.get("A",false)) and bool(c.get("F",false)) and bool(c.get("R",false)) and int(state.position)==1
	return bool(c.get("A",false)) and bool(state.heat) and bool(state.vent)
static func mini_ready(id:String,state:Dictionary)->bool:
	if EXTENSION_RULES.has(id) and EXTENSION_RULES[id].get("mini") is Callable:return bool(EXTENSION_RULES[id].mini.call(state))
	if id in ["T02","T04"]:return bool(state.clues.get("F",false)) and bool(state.clues.get("R",false))
	return bool(state.heat) and bool(state.clues.get("R",false))
static func guardian_ready(id:String,state:Dictionary)->bool:
	if EXTENSION_RULES.has(id) and EXTENSION_RULES[id].get("guardian") is Callable:return bool(EXTENSION_RULES[id].guardian.call(state))
	return gate(id,state) and bool(state.q) and bool(state.e)

```

## `project/save_slot.gd`

```gdscript
extends RefCounted
class_name TombSave
const SCHEMA:=3
const CONTENT_VERSION:="2.3.2-lantern"
const MAX_BYTES:=1500000
static func raw(path:String)->Dictionary:
	if not FileAccess.file_exists(path):return {}
	var f:=FileAccess.open(path,FileAccess.READ)
	if f==null or f.get_length()>MAX_BYTES:return {}
	var parser:=JSON.new()
	if parser.parse(f.get_as_text())!=OK:return {}
	var result=parser.data
	if not result is Dictionary:return {}
	# Preserve schema 2 and original data. Reject obvious truncation and invalid shapes.
	return result
static func migrate(data:Dictionary)->Dictionary:
	if data.is_empty():return {}
	var v:int=int(data.get("schema",-1))
	if v<2 or v>SCHEMA:return {}
	var result:=data.duplicate(true)
	if not result.get("party") is Dictionary or not result.get("player") is Array or result.player.size()!=2:return {}
	if v==2:
		result["schema"]=3;result["migrated_from"]=2
		result["content_version"]="2.0.8-lantern"
		# Original IDs are stable, optional new containers default safely.
		if not result.get("extension_records") is Dictionary:result.extension_records={}
		if not result.get("flags") is Dictionary:result.flags={}
		if result.flags.has("ENDING"):result.flags.POSTGAME=true
	if not result.has("extension_records"):result.extension_records={}
	return result
static func read_one(path:String)->Dictionary:return migrate(raw(path))
static func write(path:String,data:Dictionary)->bool:
	var existing:=raw(path)
	if not existing.is_empty() and int(existing.get("schema",-1))>SCHEMA:return false
	var payload:=data.duplicate(true);payload.schema=SCHEMA;payload.content_version=CONTENT_VERSION
	var tmp:=path+".tmp"
	var file:=FileAccess.open(tmp,FileAccess.WRITE)
	if file==null:return false
	file.store_string(JSON.stringify(payload))
	file.flush();file.close()
	if read_one(tmp).is_empty():return false
	# Keep only the prior validated slot. Crash during write never destroys the preceding valid save.
	if not read_one(path).is_empty():
		var prev_tmp:=path+".previous.tmp"
		if DirAccess.copy_absolute(ProjectSettings.globalize_path(path),ProjectSettings.globalize_path(prev_tmp))==OK:
			if DirAccess.rename_absolute(ProjectSettings.globalize_path(prev_tmp),ProjectSettings.globalize_path(path+".previous"))!=OK:
				return false
		else:return false
	return DirAccess.rename_absolute(ProjectSettings.globalize_path(tmp),ProjectSettings.globalize_path(path))==OK
static func read(path:String)->Dictionary:
	var primary:=raw(path)
	if not primary.is_empty() and int(primary.get("schema",-1))>SCHEMA:return {}
	var data:=migrate(primary)
	if not data.is_empty():return data
	# Recovery is read-only until normal gameplay makes its next save.
	return read_one(path+".previous")

```

## `project/shop.gd`

```gdscript
extends RefCounted
class_name AntiqueLedger
static var CATALOG:Dictionary={
	"bowl":{"name":"青釉旧碗","buy":12,"repair":5,"as_is":8,"sale":23,"description":"碗沿有旧裂，底足无款；寄售人允许修补。","icon":14},
	"jar":{"name":"灰陶小罐","buy":17,"repair":6,"as_is":12,"sale":30,"description":"陶胎完整，旧漆剥落。收购人确认可转售。","icon":14},
	"bolt":{"name":"旧铜门栓","buy":10,"repair":4,"as_is":7,"sale":18,"description":"铜锈包住榫口，须清理才能重新使用。","icon":13},
	"lantern":{"name":"铜灯罩","buy":20,"repair":7,"as_is":14,"sale":33,"description":"灯罩缺一枚扣针，修复后可重新点灯。","icon":15},
	"wood_case":{"name":"漆木匣","buy":18,"repair":7,"as_is":12,"sale":33,"description":"街坊寄售，有明确交接。修好旧扣可转售。","icon":12},
	"seal_blank":{"name":"旧铜镇纸","buy":15,"repair":6,"as_is":10,"sale":28,"description":"普通镇纸，非帝陵玉玺；主人同意交易。","icon":11},
	"tea_pot":{"name":"褐釉茶壶","buy":23,"repair":8,"as_is":16,"sale":40,"description":"壶嘴缺口，需保留旧釉并补配。","icon":14},
	"wood_wheel":{"name":"船轮旧轴","buy":16,"repair":5,"as_is":11,"sale":28,"description":"船工委托出售废旧轮轴，检验后清理锈蚀。","icon":13}
}
var goods:Dictionary={}
var ledger:Array[Dictionary]=[]
var commission:bool=false
var relic_actions:Dictionary={}
var selected:String="bowl"
var orders:Dictionary={}
const ORDERS:Dictionary={
	"ferry":{"name":"修渡棚绞盘","require":"K01","copper":2,"cost":4,"pay":26},
	"city":{"name":"修公秤棚铜尺","require":"K02","copper":3,"cost":6,"pay":37},
	"herbal":{"name":"补药柜扣锁","require":"K03","copper":4,"cost":8,"pay":46}
}
func _init()->void:
	for id in CATALOG:
		goods[id]={"state":"available","inspected":false}
func record(label:String,delta:int)->void:
	ledger.append({"label":label,"delta":delta})
	if ledger.size()>80:ledger.pop_front()
func buy(p,id:String)->bool:
	if not CATALOG.has(id) or goods[id].state!="available":return false
	var spec:Dictionary=CATALOG[id]
	if p.silver<spec.buy:return false
	p.silver-=int(spec.buy);goods[id].state="owned";record("收购"+spec.name,-int(spec.buy));return true
func inspect(id:String)->String:
	if not CATALOG.has(id):return ""
	goods[id].inspected=true
	return CATALOG[id].description
func repair(p,id:String)->bool:
	if not CATALOG.has(id) or goods[id].state!="owned" or not goods[id].inspected:return false
	var cost:int=CATALOG[id].repair
	if p.silver<cost:return false
	p.silver-=cost;goods[id].state="restored";record("修理"+CATALOG[id].name,-cost);return true
func sell(p,id:String)->bool:
	if not CATALOG.has(id) or not goods[id].state in ["owned","restored"] or not goods[id].inspected:return false
	var value:int=CATALOG[id].sale if goods[id].state=="restored" else CATALOG[id].as_is
	p.silver+=value;goods[id].state="sold";record("转售"+CATALOG[id].name,value);return true
func work(p)->bool:
	if commission:return false
	commission=true;p.silver+=18;record("为街坊锔补茶杯",18);return true
func handle_relic(id:String,owned:Dictionary,action:String)->bool:
	if not owned.has(id) or id.begins_with("K") or id.begins_with("E"):return false
	if action not in ["display","return","preserve"]:return false
	if relic_actions.get(id)=="return":return false
	relic_actions[id]=action
	owned[id].condition={"display":"仅展出原痕与出处","return":"交乡约所登记，等待认领","preserve":"原痕保留"}[action]
	record("旧物 "+owned[id].name+"："+owned[id].condition,0)
	return true
func complete_order(p,id:String,flags:Dictionary,at_town:bool)->bool:
	if not at_town or not ORDERS.has(id) or orders.get(id,false):return false
	var spec:Dictionary=ORDERS[id]
	if not flags.get(spec.require,false) or p.silver<int(spec.cost) or int(p.inventory.scrap)<int(spec.copper):return false
	p.inventory.scrap-=int(spec.copper);p.silver-=int(spec.cost);record(spec.name+"工料",-int(spec.cost))
	p.silver+=int(spec.pay);record(spec.name+"工钱",int(spec.pay));orders[id]=true
	return true
func snapshot()->Dictionary:
	return {"goods":goods.duplicate(true),"ledger":ledger.duplicate(true),"commission":commission,"orders":orders.duplicate(true),"relic_actions":relic_actions.duplicate(true)}
func restore(data:Dictionary)->void:
	if data.get("goods") is Dictionary:
		for id in CATALOG:
			var entry=data.goods.get(id,{})
			if entry is Dictionary and entry.get("state") in ["available","owned","restored","sold"]:
				goods[id]={"state":entry.state,"inspected":bool(entry.get("inspected",false))}
	commission=bool(data.get("commission",false))
	orders=data.get("orders",{}).duplicate(true) if data.get("orders") is Dictionary else {}
	ledger.clear()
	if data.get("ledger") is Array:
		for entry in data.ledger:
			if entry is Dictionary:ledger.append({"label":str(entry.get("label","")),"delta":int(entry.get("delta",0))})
	relic_actions=data.get("relic_actions",{}).duplicate(true) if data.get("relic_actions") is Dictionary else {}

```

## `project/sluice_duel.gd`

```gdscript
extends RefCounted
## 冲过排水栅或拆掉木偶。等待玩家指令时不经过回合。
const LIMIT := 156
const PREDICT := ["顶篙","横扫","拔篙"]
var hp:=LIMIT
var phase:=2
var focus:=1
var by_grate:=false
var result:=""
var text:="拔篙时，它看不见身后的排水栅。"
var just_hit:=0
var hurt:=0
var cue:=0
var turn:=1

func hint()->String:
	if phase==0:
		return "它要朝栅栏冲来。现在侧闪！" if by_grate else "篙尖直指领队。格挡能积攒气力。"
	if phase==1:
		return "横扫波及全队，格挡可护住同伴。"
	return "拔篙时可以敲栅引它转向，或趁机重击。"

func command(k:String,p)->bool:
	if result!="" or k not in ["短击","重击","格挡","敲栅","侧闪","撤离","包扎"]:
		return false
	text=""
	just_hit=0
	hurt=0
	cue=1
	if k=="撤离":
		result="retreat"
		return true
	if k=="重击" and focus<2:
		text="重击要两格气力，短击或格挡可以蓄力。"
		return false
	if k=="敲栅" and phase!=2:
		text="等木篙卡进砖缝再敲，才引得动它。"
		return false
	if k=="包扎" and not p.use_bandage(p.selected()):
		text="这位队员无需包扎，或绷带已用尽。"
		return false
	var who:String=p.selected()
	var power:int=p.stat(who,"attack")
	if k=="短击" or k=="重击":
		just_hit=power+(8 if phase==2 else 0)
		if k=="重击":
			just_hit+=power+14
			focus-=2
		else:focus=mini(3,focus+1)
		just_hit=mini(hp,just_hit)
		hp-=just_hit
		cue=12
		text=p.PEOPLE[who].name+"击中木偶，耐久 −%d。"%just_hit
		if hp==0:
			result="broken"
			return true
	elif k=="敲栅":
		by_grate=true
		text="它听见响动，木篙对准了排水栅。"
		cue=10
	elif k=="侧闪" and phase==0 and by_grate:
		result="divert"
		cue=15
		return true
	elif k=="格挡":
		focus=mini(3,focus+1)
		text="横篙护住队伍，积攒一格气力。"
	elif k=="包扎":
		text="绑紧绷带，稳住了伤势。"
	var targets:Array=[]
	if phase==0 and k!="侧闪":
		targets=[who]
	elif phase==1:
		targets=p.roster
	if phase==0 and k=="侧闪":text="篙尖擦着肩头过去了。"
	if phase==2 and k=="侧闪":text="木篙还卡在缝里，你后撤了一步。"
	for id in targets:
		var damage:=36 if phase==0 else 24
		if k=="格挡":damage=damage/3
		var loss:=maxi(1, damage-int(p.stat(id,"guard")))
		var m:Dictionary=p.members[id]
		hurt+=mini(loss,m.hp)
		if loss>=m.hp:result="lost"
		m.hp=maxi(1,m.hp-loss)
	if hurt>0:text+=" 我方损失 %d。"%hurt
	if phase==0:by_grate=false
	phase=(phase+1)%3
	turn+=1
	return true

```

## `project/south_ending.gd`

```gdscript
extends RefCounted
class_name SouthEnding
const RECORD:="V2_HEARING"
const RESCUE_SITES:Dictionary={"16,22":"N02","7,16":"N04","7,10":"N07","24,10":"N09"}
const PEOPLE:Dictionary={
	"N02":{"name":"阿岑","line":"我能走，请先把横木放下。"},
	"N04":{"name":"周汀","line":"借我一根绳，出去以后我愿留下自己的证词。"},
	"N07":{"name":"柯顺","line":"我想先回家，别让船行知道住址。"},
	"N09":{"name":"梁九","line":"碗底的字是我写的。把锯子借来，我自己也能帮忙。"}
}
const RESULTS:Dictionary={
	"V2_G01":{"title":"灯船归岸","text":"四位潜水工已安全上岸，证词分别由本人决定是否交出。"},
	"V2_G02":{"title":"九门见证","text":"以船行新锁印、账单和当代证据公开调查；本人姓名住址不予公开。"},
	"V2_G03":{"title":"留门待援","text":"原证和旧声独立封存；逃生门保持开放，已辨认之人仍可继续救援。"}
}
static func state(game)->Dictionary:
	var v=game.extension_records.get(RECORD,{})
	return v if v is Dictionary else {}
static func ready(game)->bool:
	if not game.world_flags.get("RETURNED_T12",false) or not game.world_flags.get("E11",false) or not game.world_flags.get("E12",false) or not game.relics.has("O12"):return false
	for i in range(7,13):
		if not game.world_flags.get("RETURNED_T%02d"%i,false):return false
	return true
static func init_case(game)->bool:
	if not ready(game):return false
	var s:=state(game).duplicate(true)
	if not s.has("rescues"):s["rescues"]={}
	s["truth"]=["七百年前，九户造船匠借九门救出修陵工。","新船行重用通道并囚禁潜水工，逼他们取旧陵遗物。","旧回砂重复早年的呼声；第九碗及四份活声属于当下。"]
	game.extension_records[RECORD]=s
	game.world_flags["V2_TRUTH"]=true
	return true
static func prepare(game)->bool:
	if game.surface!="town" or not init_case(game) or game.world_flags.get("V2_RESCUE_READY",false):return false
	var s:=state(game);s["saw"]=true
	game.world_flags["V2_RESCUE_READY"]=true
	game.party.silver+=30;game.party.lamp=80
	game.party.add_loot("oil",4);game.party.add_loot("bandage",2)
	return true
static func site(c:Vector2i)->String:return str(RESCUE_SITES.get("%d,%d"%[c.x,c.y],""))
static func status(game,id:String)->String:
	return str(state(game).get("rescues",{}).get(id,"waiting"))
static func count(game,which:String)->int:
	var n:=0
	for x in state(game).get("rescues",{}).values():
		if x==which:n+=1
	return n
static func release(game)->bool:
	if game.region_id!="T11" or game.surface!="tomb" or game.cell(game.player)!="L" or not game.world_flags.get("V2_RESCUE_READY",false):return false
	var id:=site(game.player)
	if not PEOPLE.has(id) or not game.south_regions.door_live(game.region_mech).has(id):return false
	if status(game,id)!="waiting":return false
	var s:=state(game);s.rescues[id]="freed"
	return true
static func escort_return(game)->int:
	if game.region_id!="T11" or game.cell(game.player)!="S" or game.surface!="tomb":return 0
	var s:=state(game)
	var rescued:Dictionary=s.get("rescues",{})
	var n:=0
	for id in rescued:
		if rescued[id]=="freed":
			rescued[id]="safe";game.world_flags["V2_SAFE_"+id]=true;n+=1
	if n>0:game.world_flags["V2_RESCUE_RETURNED"]=true
	return n
static func interrupted(game)->void:
	var s:=state(game)
	for id in s.get("rescues",{}):
		if s.rescues[id]=="freed":s.rescues[id]="waiting"
static func ending(game,id:String)->bool:
	if game.surface!="town" or not ready(game) or not RESULTS.has(id) or game.world_flags.has("V2_ENDING"):return false
	var safe:=count(game,"safe")
	if id=="V2_G01" and safe!=4:return false
	if id=="V2_G02":
		if safe<2:return false
		for i in range(7,13):
			if not game.world_flags.get("E%02d"%i,false):return false
	if id=="V2_G03" and count(game,"freed")>0:return false
	init_case(game)
	var s:=state(game);s["result"]=id;s["rescued_at_ending"]=safe
	s["kunlun"]="黑陨石上有旧铜带和昆仑工台矿纹，第三卷的线索。"
	s["public_without_names"]=id=="V2_G02"
	game.world_flags["V2_ENDING"]=id;game.world_flags["V2_POSTGAME"]=true;game.world_flags["V2_KUNLUN"]=true
	return true

```

## `project/south_market.gd`

```gdscript
extends RefCounted
class_name SouthMarket
const Registry=preload("res://content_registry.gd")
const Party=preload("res://party.gd")
const Shop=preload("res://shop.gd")
static func install()->void:
	if not Party.PEOPLE.has("luo_xun"):
		Registry.register_character("luo_xun",{"name":"罗汛","profession":"南海引航员","max_hp":103,"max_stamina":118,"attack":21,"guard":9,"carry":18,"skill":"缆索护航","art":"res://assets/south/luo_xun.jpg"},rope_skill)
	if not Party.EQUIPMENT.has("south_diving"):
		Registry.register_equipment("south_diving",{"name":"铜皮潜护衣","slot":"body","weight":3,"attack":0,"guard":12,"price":42,"art":"res://assets/south/south_diving.jpg"})
	if not Party.EQUIPMENT.has("south_hook"):
		Registry.register_equipment("south_hook",{"name":"船工撬钩","slot":"weapon","weight":3,"attack":14,"guard":1,"price":39,"art":"res://assets/south/south_hook.jpg"})
	if not Shop.CATALOG.has("south_compass"):
		Registry.register_antique("south_compass",{"name":"旧船罗盘","buy":24,"repair":8,"as_is":17,"sale":42,"description":"船东自愿寄售的废旧罗盘，非任一墓的历史证据。","icon":14,"art":"res://assets/south/south_compass.jpg"})
static func rope_skill(b,id:String,target:int)->Dictionary:
	for ally in b.order:b.guarded[ally]=true
	return {"damage":b.strike(target,b.party.stat(id,"attack")+9,4),"log":"罗汛以缆索稳住同伴，护航并击中目标。"}
static func oxygen_discount(p)->int:
	for id in p.roster:
		if p.members[id].get("body","")=="south_diving":return 1
	return 0
static func open_contact(game)->bool:
	if not game.world_flags.get("V2_OPEN",false) or game.surface!="town":return false
	game.party.invitations["luo_xun"]=true
	return true

```

## `project/south_regions.gd`

```gdscript
extends RefCounted
class_name SouthRegions
## Independent regional content for Volume II. Fixed IDs append only.
const Registry=preload("res://content_registry.gd")
const Regions=preload("res://regions.gd")
const Extensions=preload("res://tomb_extensions.gd")
const Combat=preload("res://combat.gd")
const MAP_T07:Array=[
"#######################",
"#######################",
"#######################",
"#####.....K.O.....#...#",
"#####.............#...#",
"#####...E..D...Q..h.r.#",
"#####..........P..#...#",
"#####.............#...#",
"###########G###########",
"###.................###",
"###........B........###",
"###.........~~~~~~..###",
"###........F........###",
"#####.#####.###########",
"####..M.~~~~~~~....####",
"##t................#..#",
"##.r.......V...R...w..#",
"##.....A...........#.r#",
"####.......S.......#..#",
"#######################",
"#######################",
]
static func install()->void:
	install_ship()
	install_altar()
	install_coral()
	install_city()
	install_doors()
	install_abyss()
static func install_ship()->void:
	if Regions.MAPS.has("T07"):return
	for entry in [
		["ship_crab","锈壳蟹",76,20,7,21,"mob","ship_crab"],
		["ship_mini","绳索水手",198,27,10,40,"mini","ship_mini"],
		["ship_guard","无面船长",318,34,14,68,"guardian","ship_guard"]]:
		var path:String="res://assets/south/"+entry[7]+".jpg"
		# Original region art is installed with the source package.
		Registry.register_monster(entry[0],{"name":entry[1],"hp":entry[2],"attack":entry[3],"guard":entry[4],"reward":entry[5],"kind":entry[6],"art":path})
	Registry.register_map("T07",MAP_T07,{
		"name":"断桅船冢 · 第七墓","mini":"ship_mini","guardian":"ship_guard","mob":"ship_crab",
		"k":"K07","e":"E07","o":"O07","relic":"无面舵牌","owner":"沉船造船匠手记",
		"mechanic":"压舱配平与泵水","mini_prompt":"绳索水手拖着横缆，舱倾时会扫过脚边。",
		"guardian_prompt":"无面船长握着腐朽船钩；找出舵机真正牵引的那条缆。",
		"mini_alt":"松缆配平","guard_alt":"锁舵止响","clue":"旧沉船货单有第九门记号，沉货与人不该混记。",
		"requires":["V2_OPEN"],"spawn":[11,18],"theme":Color(.86,.95,.95)
	},{"inspect":ship_inspect,"gate":ship_gate,"mini":ship_mini,"guardian":ship_guard})
	Extensions.PLAN["T07"]={"size":Vector2i(23,21),"rooms":[],"paths":[],"marks":{},"clues":{"15,6":"舱壁夹层的榫钉朝向海底，按外侧铆钉可开启。"},"hidden":{"18,5":"15,6"},"rewards":{"20,5":{"name":"船匠夹层旧工钱盒","silver":25,"item":"oil","qty":3},"3,16":{"name":"船工工具囊","silver":14,"item":"food","qty":3},"21,17":{"name":"舱底检修袋","silver":19,"item":"bandage","qty":2}}}
static func ship_inspect(tile:String,s:Dictionary)->String:
	match tile:
		"A":s.clues.A=true;return "船体向右倾，旧水线比左舷高；先看松缆、再调压舱。"
		"R":s.clues.R=true;return "横缆连着配重，不是船员的腰绳。松开旧索。"
		"V":
			if not s.clues.get("A",false):return "先观察船体旧水线。"
			s.position=posmod(int(s.position)+1,3);s.vent=false
			return ["压舱移到低舷，船体右倾。","压舱居中，船体配平。","压舱越过中线，船体左倾。"][s.position]
		"F":
			if int(s.position)!=1 or not s.clues.get("R",false):return "船体还倾斜或横缆未松，泵水会回流。"
			s.vent=true;return "配平后启动舱底泵，积水退入海里。"
		"Q":
			if not s.vent:return "舵机浸在水中，先排水。"
			s.q=true;return "舵轴只牵着九门运货的链，锁住它便可让船长停下。"
	return "船舱没有可操作部件。"
static func ship_gate(s:Dictionary)->bool:
	return int(s.position)==1 and bool(s.vent) and bool(s.clues.get("R",false))
static func ship_mini(s:Dictionary)->bool:
	return int(s.position)==1 and bool(s.clues.get("R",false))
static func ship_guard(s:Dictionary)->bool:
	return ship_gate(s) and bool(s.q) and bool(s.e)
static func surface_tile(id:String,t:String,c:Vector2i,state:Dictionary)->String:
	if id=="T07" and t=="~" and state.get("vent",false):return "."
	if id=="T08" and t=="~" and int(state.position)==0:return "."
	return t

const MAP_T08:Array=[
"#########################",
"#########################",
"#########################",
"######.....K.O.....######",
"######.............#....#",
"######.............#....#",
"######......D....P.h..r.#",
"######..E..........#....#",
"######.............#....#",
"######.............######",
"############G############",
"##########.....##########",
"###.........Q.........###",
"###.~~~~~.~~~~~.~~~~~.###",
"###...................###",
"###....F....B....R....###",
"###..M................###",
"####.................####",
"####........V........####",
"####.A...............####",
"####.r......S.......t####",
"####.................####",
"#########################",
]
static func install_altar()->void:
	if Regions.MAPS.has("T08"):return
	for entry in [
		["sea_star","海棘星",84,22,8,23,"mob","sea_star"],
		["sea_mini","守潮使",212,29,11,44,"mini","sea_mini"],
		["sea_guard","海神娘娘",336,35,14,74,"guardian","sea_guard"]]:
		Registry.register_monster(entry[0],{"name":entry[1],"hp":entry[2],"attack":entry[3],"guard":entry[4],"reward":entry[5],"kind":entry[6],"art":"res://assets/south/"+entry[7]+".jpg"})
	Registry.register_map("T08",MAP_T08,{
		"name":"海神祭坛 · 第八墓","mini":"sea_mini","guardian":"sea_guard","mob":"sea_star","k":"K08","e":"E08","o":"O08",
		"relic":"潮刻铜盏","owner":"海坛九户祭海联记","mechanic":"潮位与三祭序",
		"mini_prompt":"守潮使沿水刻移动，潮池不能乱换。","guardian_prompt":"海神娘娘面前的供盏只应向海归位，别把求救当祭品。",
		"mini_alt":"依潮刻归盏","guard_alt":"退潮解祭环","clue":"祭品名册上的第九户不是人祭名册，留下潮刻与船舱的对应。",
		"requires":["RETURNED_T07"],"spawn":[12,20],"theme":Color(.81,1.03,1.02)
	},{"inspect":altar_inspect,"gate":altar_gate,"mini":altar_mini,"guardian":altar_guard})
	Extensions.PLAN["T08"]={"size":Vector2i(25,23),"rooms":[],"paths":[],"marks":{},"clues":{"17,6":"祭纹下的石缝与第九盏相通，退潮时暗门可以推开。"},"hidden":{"19,6":"17,6"},"rewards":{"22,6":{"name":"祭坛潮刻密室","silver":28,"item":"oil","qty":3},"5,20":{"name":"潮工备用粮","silver":15,"item":"food","qty":4}}}
static func altar_inspect(tile:String,s:Dictionary)->String:
	match tile:
		"A":s.clues.A=true;return "三潮刻：退潮置盐，涨潮置鱼，满潮置第九盏；完成后再退潮开门。"
		"V":
			if not s.clues.get("A",false):return "先读潮历，不可盲动水环。"
			s.position=posmod(int(s.position)+1,3)
			return ["退潮：石阶露出。","涨潮：水漫中阶。","满潮：两侧祭池相连。"][s.position]
		"F","R","Q":
			if not s.clues.get("A",false):return "潮历尚未读明。"
			var offerings:Array=s.get("offerings",[])
			if offerings.size()==3:return "三件供品都已按潮刻归位，不必重复。"
			var expect:Array=["F","R","Q"]
			if tile!=expect[offerings.size()] or int(s.position)!=offerings.size():
				s["offerings"]=[];s.q=false
				return "潮刻或祭序不符，供盘退回初始状态。"
			offerings.append(tile);s["offerings"]=offerings;s.q=offerings.size()==3
			return ["盐盏在退潮露出的石面上稳住。","铜鱼随涨潮浮向第二祭位。","第九盏满潮归位，须退潮打开北门。"][offerings.size()-1]
	return "祭坛已被潮水冲洗。"
static func altar_gate(s:Dictionary)->bool:return int(s.position)==0 and s.get("offerings",[]).size()==3
static func altar_mini(s:Dictionary)->bool:return s.get("offerings",[]).size()>=2
static func altar_guard(s:Dictionary)->bool:return altar_gate(s) and bool(s.e) and bool(s.q)

const MAP_T09:Array=[
"###########################",
"###########################",
"###########################",
"#########..K...O..#########",
"######...............######",
"######.......D.......#....#",
"######...............#....#",
"######...E.......Q.P.h..r.#",
"######...............#....#",
"######.......U.......#....#",
"#############G#############",
"#######.......~~~~~~#######",
"#######......B......#######",
"#####.....###.###.....#####",
"#####.................#####",
"#####........F........#####",
"#####..M..............#####",
"########...........########",
"#####........V........#####",
"#####..~~~~~..........#####",
"#####.r...R........t..#####",
"#####...A.............#####",
"#####........S........#####",
"###########################",
"###########################",
]
static func install_coral()->void:
	if Regions.MAPS.has("T09"):return
	for entry in [
		["coral_eel","礁隙鳗",91,24,7,25,"mob","coral_eel"],
		["coral_mini","抱礁役偶",230,30,13,47,"mini","coral_mini"],
		["coral_guard","千手尸珊瑚",354,37,15,80,"guardian","coral_many_guard"]]:
		Registry.register_monster(entry[0],{"name":entry[1],"hp":entry[2],"attack":entry[3],"guard":entry[4],"reward":entry[5],"kind":entry[6],"art":"res://assets/south/"+entry[7]+".jpg"})
	Registry.register_map("T09",MAP_T09,{
		"name":"珊瑚尸林 · 第九墓","mini":"coral_mini","guardian":"coral_guard","mob":"coral_eel","k":"K09","e":"E09","o":"O09",
		"relic":"珊瑚缚线铜扣","owner":"海底造船匠逃生绳索","mechanic":"潜水气量与引线",
		"mini_prompt":"抱礁役偶拽动珊瑚根上的绳，先稳住引线。","guardian_prompt":"千手尸珊瑚堵住旧逃生水道；识出气路、纤绳与旧扣。",
		"mini_alt":"扣牢引线","guard_alt":"放通气道","clue":"铜扣上的工匠标记证实此路原为生人逃出，不是祭品的路。",
		"requires":["RETURNED_T08"],"spawn":[13,22],"theme":Color(.85,1.03,1.13)
	},{"inspect":coral_inspect,"gate":coral_gate,"mini":coral_mini,"guardian":coral_guard})
	Extensions.PLAN["T09"]={"size":Vector2i(27,25),"rooms":[],"paths":[],"marks":{},"clues":{"19,7":"珊瑚后钉有修陵工的铜扣记号，移开浮枝露出旧检修室。"},"hidden":{"21,7":"19,7"},"rewards":{"24,7":{"name":"珊瑚夹层气囊工具","silver":30,"item":"oil","qty":3},"6,20":{"name":"潜水工备用粮","silver":14,"item":"food","qty":4}}}
static func coral_inspect(tile:String,s:Dictionary)->String:
	match tile:
		"A":s.clues.A=true;return "潜水钟上刻着换气记号；每格都耗气，沿引线返回气龛。"
		"R":
			if not s.clues.get("A",false):return "先看气龛上的引线标记。"
			s.clues.R=true;s["line"]=true;return "扣上回程引线，减少潜水体力损耗。"
		"V":
			if not s.get("line",false):return "没有引线，盲扳水下气阀很危险。"
			s.heat=true;return "打开旧输气阀，空气沿铜管送往中部气龛。"
		"F":
			if not s.heat:return "气龛还未有气，先开输气阀。"
			s.vent=true;return "中部气龛充气，定位出口，解锁深水门。"
		"Q":
			if not s.vent:return "气路未稳，不可搬动珊瑚根。"
			s.q=true;return "沿逃生绳松开珊瑚缚扣，给千手尸珊瑚下的水道留出空隙。"
	return "这里是珊瑚间的潜水路线。"
static func coral_gate(s:Dictionary)->bool:return bool(s.get("line",false)) and bool(s.heat) and bool(s.vent)
static func coral_mini(s:Dictionary)->bool:return bool(s.get("line",false)) and bool(s.vent)
static func coral_guard(s:Dictionary)->bool:return coral_gate(s) and bool(s.e) and bool(s.q)
static func deep_air(id:String,t:String,state:Dictionary)->bool:
	if id=="T09":return t in ["S","A","U"] or (t=="F" and bool(state.get("heat",false)))
	if id=="T10":return t in ["S","A","U"]
	if id=="T12":return t in ["S","A","U"] or (t=="F" and bool(state.get("bridge",false)))
	return false
static func deep(id:String)->bool:return id in ["T09","T10","T12"]
static func oxygen_cost(id:String,t:String,state:Dictionary)->int:
	if not deep(id) or t=="#" or deep_air(id,t,state):return 0
	var n:=8 if t=="~" else 6
	if id=="T10":n-=1
	if id=="T12" and t=="J":n+=3
	if state.get("line",false):n-=2
	if state.get("vent",false):n-=1
	return maxi(2,n)

const MAP_T10:Array=[
"###################################",
"###################################",
"###################################",
"###################################",
"#########......K...O......#########",
"#########..#..#.....#..#..#......##",
"#########........D........#......##",
"#########...E.........Q.P.h...r..##",
"#########.................#.U....##",
"#########..#..#.....#..#..#......##",
"#########........U........#......##",
"#################G#################",
"###..........#.......#..........###",
"###...#......#.......#......#...###",
"###..r#......#...V...#......#r..###",
"###....R.....#.......#.....F....###",
"###...##.##..#...U...#.#.#.##...###",
"###...#.....................#...###",
"###.....U....#...B...#....U.....###",
"###...#......#.......#......#...###",
"###.t........#~~~~~~~#........t.###",
"###..........#.M.....#..........###",
"##########...............##########",
"##########...............##########",
"##########.......A.......##########",
"##########...............##########",
"##########.......S.......##########",
"###################################",
"###################################",
]
static func install_city()->void:
	if Regions.MAPS.has("T10"):return
	for entry in [
		["city_sea_mob","铜鳞机关兽",96,25,10,27,"mob","city_sea_mob"],
		["city_sea_mini","沉街巡将",244,31,14,49,"mini","city_sea_mini"],
		["city_sea_guard","镇海石将",379,39,17,86,"guardian","city_sea_guard"]]:
		Registry.register_monster(entry[0],{"name":entry[1],"hp":entry[2],"attack":entry[3],"guard":entry[4],"reward":entry[5],"kind":entry[6],"art":"res://assets/south/"+entry[7]+".jpg"})
	Registry.register_map("T10",MAP_T10,{
		"name":"沉海古城 · 第十墓","mini":"city_sea_mini","guardian":"city_sea_guard","mob":"city_sea_mob","k":"K10","e":"E10","o":"O10",
		"relic":"海城双街界牌","owner":"沉海古城原双街住户公簿","mechanic":"双城街自由勘查",
		"mini_prompt":"沉街巡将只巡一条街道，把另一街的民户牌示给它看。","guardian_prompt":"镇海石将封住北府；东西街的住户簿是打开府门的依据。",
		"mini_alt":"示出民户牌","guard_alt":"校对双街界牌","clue":"东西城街的门牌都指向九户阴宅，原城不是祭坑。",
		"requires":["RETURNED_T09"],"spawn":[17,26],"theme":Color(.75,.92,1.12)
	},{"inspect":city_inspect,"gate":city_gate,"mini":city_mini,"guardian":city_guard})
	Extensions.PLAN["T10"]={"size":Vector2i(35,29),"rooms":[],"paths":[],"marks":{},"clues":{"24,7":"北府东侧的门簿架下露着一段旧城档案密室。"},"hidden":{"26,7":"24,7"},"rewards":{"5,14":{"name":"西街工匠寄存柜","silver":21,"item":"food","qty":5},"29,14":{"name":"东街渡商物资柜","silver":23,"item":"oil","qty":3},"30,7":{"name":"北府档案密室","silver":34,"item":"bandage","qty":3}}}
static func city_inspect(tile:String,s:Dictionary)->String:
	match tile:
		"A":
			s.clues.A=true;s["line"]=true;return "城南有连通气龛的导线。东西两街可自由先后勘查，北府有双街锁。"
		"R":
			s.clues.R=true;return "西街住户界牌抄下，和东街公簿相互独立。"
		"F":
			s.clues.F=true;return "东街公簿记录沉城前的搬迁人家。"
		"V":
			if not bool(s.clues.get("R",false)) or not bool(s.clues.get("F",false)):return "双街公簿尚缺一边。先自由探索东西街。"
			s.vent=true;return "双实簿卡扣解开，北府水道疏通。"
		"Q":
			if not s.vent:return "北府的界牌需校对双街公簿。"
			s.q=true;return "镇海石将手中并非祭令，而是两街共同归档的界牌。"
	return "此处是沉海古城旧街道。"
static func city_gate(s:Dictionary)->bool:return bool(s.vent) and bool(s.clues.get("R",false)) and bool(s.clues.get("F",false))
static func city_mini(s:Dictionary)->bool:return bool(s.clues.get("R",false)) or bool(s.clues.get("F",false))
static func city_guard(s:Dictionary)->bool:return city_gate(s) and bool(s.q) and bool(s.e)

const MAP_T11:Array=[
"#################################",
"#################################",
"#################################",
"########.......K.......O.......##",
"########.......................##",
"########..E........D......Q..r.##",
"########.......................##",
"##############################G##",
"##############################.##",
"####.......##.......##.......#.##",
"####...L...##.......##..Lr...#.##",
"#######H########H########H####.##",
"##.....N........N........N...V.##",
"##.###########################.##",
"##.###########################.##",
"##.#.......##.......##.......#.##",
"##.#...L...##...r...##.......#.##",
"##.####H########H########H####.##",
"##.....N........NB.......N.....##",
"##.###########################.##",
"##.###########################.##",
"##.#.......##.......##.......#.##",
"##.#...r...##...L...##.......#.##",
"##.####H########H########H####.##",
"##.....N........NM.......N...t.##",
"##.#######.............#######.##",
"##.#######....A........#######.##",
"##########......S......##########",
"#################################",
]
const DOOR_IDS:Dictionary={
	"7,24":"N01","16,24":"N02","25,24":"N03","7,18":"N04","16,18":"N05","25,18":"N06","7,12":"N07","16,12":"N08","25,12":"N09"
}
const DOOR_ECHO:Dictionary={
	"N01":{"kind":"old","hear":"旧声：今夜潮水三尺，放饭。","knock":"敲门后仍原样重复：今夜潮水三尺，放饭。"},
	"N02":{"kind":"live","hear":"门内：外面是不是来人了？","knock":"你敲两下，里面回两下：我听见了！"},
	"N03":{"kind":"old","hear":"旧声：第一根船梁已备好。","knock":"同一节拍重复，没有回应敲门。"},
	"N04":{"kind":"live","hear":"门内：别拉门，我的手在缝里。","knock":"你问能否后退，他回答：好了，已经退开。"},
	"N05":{"kind":"old","hear":"旧声：三更开闸，五更回船。","knock":"问今天日期，只重复三更、五更。"},
	"N06":{"kind":"old","hear":"旧声：九户都来按手印。","knock":"你敲门，声音仍在原句同一位置重起。"},
	"N07":{"kind":"live","hear":"门内：灯要熄了，有油吗？","knock":"你说有干粮，他回答：先留给隔壁的人。"},
	"N08":{"kind":"old","hear":"旧声：船行交货，九门清点。","knock":"问交到哪儿，仍是原来的声段。"},
	"N09":{"kind":"live","hear":"门内：那只碗上的字是我刻的！","knock":"你提起锯子，他说：锯子到了就能割断横木。"}
}
static func install_doors()->void:
	if Regions.MAPS.has("T11"):return
	for entry in [
		["door_mob","铜锁役偶",104,26,11,29,"mob","door_mob"],
		["door_mini","索门役将",260,33,15,54,"mini","door_mini"],
		["door_guard","守门老人",390,40,17,92,"guardian","door_guard"]]:
		Registry.register_monster(entry[0],{"name":entry[1],"hp":entry[2],"attack":entry[3],"guard":entry[4],"reward":entry[5],"kind":entry[6],"art":"res://assets/south/"+entry[7]+".jpg"})
	Registry.register_map("T11",MAP_T11,{
		"name":"九户阴宅 · 第十一墓","mini":"door_mini","guardian":"door_guard","mob":"door_mob","k":"K11","e":"E11","o":"O11",
		"relic":"九门连名木契","owner":"九户造船匠共同留契","mechanic":"辨听九门旧声与活声",
		"mini_prompt":"索门役将只识门牌，须先记录至少三扇门。","guardian_prompt":"守门老人守着被囚的潜水人，不能把七百年旧声误认作生者。",
		"mini_alt":"出示辨声记录","guard_alt":"出示九门实证","clue":"旧的逃生门与船行如今的锁印并非同年代；有新的求救者。",
		"requires":["RETURNED_T10"],"spawn":[16,27],"theme":Color(1.04,.88,.73)
	},{"inspect":door_inspect,"gate":door_gate,"mini":door_mini,"guardian":door_guard})
	Extensions.PLAN["T11"]={"size":Vector2i(33,29),"rooms":[],"paths":[],"marks":{},"clues":{},"hidden":{},"rewards":{"7,22":{"name":"一户旧米柜","silver":13,"item":"food","qty":4},"16,16":{"name":"五户木契匣","silver":20,"item":"oil","qty":3},"25,10":{"name":"九户新置药袋","silver":27,"item":"bandage","qty":3},"29,5":{"name":"北堂守门灯油柜","silver":12,"item":"oil","qty":5}}}
static func door_id(c:Vector2i)->String:return str(DOOR_IDS.get("%d,%d"%[c.x,c.y],""))
static func door_state(s:Dictionary,id:String)->Dictionary:
	if not s.has("doors"):s["doors"]={}
	return s.doors.get(id,{"heard":false,"knocked":false,"classified":"","errors":0})
static func door_total(s:Dictionary)->int:
	var n:=0
	for v in s.get("doors",{}).values():
		if str(v.get("classified",""))!="":n+=1
	return n
static func door_live(s:Dictionary)->Array:
	var ids:Array=[]
	for id in s.get("doors",{}):
		if s.doors[id].get("classified","")=="live":ids.append(id)
	ids.sort();return ids
static func door_open(c:Vector2i,s:Dictionary)->bool:
	var id:=door_id(c+Vector2i.DOWN)
	return not id.is_empty() and not str(door_state(s,id).classified).is_empty()
static func door_command(s:Dictionary,id:String,cmd:String)->String:
	if not DOOR_ECHO.has(id):return "此门无可辨记录。"
	var v:=door_state(s,id)
	var line:Dictionary=DOOR_ECHO[id]
	match cmd:
		"听声":
			v.heard=true;s.doors[id]=v;return line.hear
		"叩门":
			v.knocked=true;s.doors[id]=v;return line.knock
		"旧声","活声":
			if not v.heard or not v.knocked:return "先听一遍，再叩门核对是否有回应。"
			if not str(v.classified).is_empty():return "此门已经核实。"
			if line.kind!=("old" if cmd=="旧声" else "live"):
				v.errors+=1;s.doors[id]=v;return "判断与回应不符，门锁尚闭合。"
			v.classified=line.kind;s.doors[id]=v
			return "旧回声已登记，旧门锁松开。" if line.kind=="old" else "确认真实回应，门锁松开；潜水工名单单独记下。"
	return "没有任何动作。"
static func door_inspect(tile:String,s:Dictionary)->String:
	match tile:
		"A":s.clues.A=true;return "九户门牌各异；旧声不理会敲门，活人会应答。每户先听后叩。"
		"V":
			if door_total(s)!=9:return "九门辨声尚差%d扇。"%[9-door_total(s)]
			s.vent=true;return "九份记录对齐，分出真实求救与旧回声，北面锁开启。"
		"Q":
			if not s.vent:return "先辨全九门。"
			s.q=true;return "旧门为逃生而设，如今的横木是后来船行加装。"
	return "走到每扇门前听声、叩门并辨认。"
static func door_gate(s:Dictionary)->bool:return s.get("vent",false) and door_total(s)==9
static func door_mini(s:Dictionary)->bool:return door_total(s)>=3
static func door_guard(s:Dictionary)->bool:return door_gate(s) and bool(s.q) and bool(s.e)

const MAP_T12:Array=[
"###################################",
"###################################",
"###################################",
"###################################",
"########...................########",
"########.......K...O.......#.....##",
"########...#...#...#...#...#.....##",
"########................P..h..r..##",
"########.........D.........#.....##",
"########...................#.U...##",
"########~~~~...........~~~~#.....##",
"########...#...#...#...#...#.....##",
"########...................########",
"########.........U.........########",
"#################G#################",
"#########.................#########",
"#########......Q.E.Z......#########",
"#########.r...............#########",
"#########...X.........Y...#########",
"#########.~~~~~~~..~~~~~~.#########",
"#########........U........#########",
"#########.................#########",
"#################J#################",
"#######..........B..........#######",
"#######.............~~~~~~~.#######",
"#######..........F..........#######",
"#######.~~~~~~..............#######",
"#######..........V..........#######",
"#######...M.................#######",
"#######..........U..R.......#######",
"#######....r.............t..#######",
"#######.......A.............#######",
"#######..........S..........#######",
"###################################",
"###################################",
]
static func install_abyss()->void:
	if Regions.MAPS.has("T12"):return
	for entry in [
		["abyss_mob","归墟铜螯",115,28,13,33,"mob","abyss_mob"],
		["abyss_mini","坠衡司",278,35,17,60,"mini","abyss_mini"],
		["abyss_guard","归墟王",438,43,20,106,"guardian","abyss_guard"]]:
		Registry.register_monster(entry[0],{"name":entry[1],"hp":entry[2],"attack":entry[3],"guard":entry[4],"reward":entry[5],"kind":entry[6],"art":"res://assets/south/"+entry[7]+".jpg"})
	Registry.register_map("T12",MAP_T12,{
		"name":"归墟王陵 · 第十二墓","mini":"abyss_mini","guardian":"abyss_guard","mob":"abyss_mob","k":"K12","e":"E12","o":"O12",
		"relic":"归墟黑陨石","owner":"归墟王陵工台母矿","mechanic":"深海裂隙与三层压闸",
		"mini_prompt":"坠衡司按水压行事，必须让旧配重与跨裂隙桥同步。","guardian_prompt":"归墟王的三压环装着旧回声，真正的逃生路在水压平衡后出现。",
		"mini_alt":"校准坠衡","guard_alt":"分离三压环","clue":"旧工台记录回砂为逃生导声；新锁印属于当代船行，不能混写。",
		"requires":["RETURNED_T11"],"spawn":[17,32],"theme":Color(.73,.88,1.10)
	},{"inspect":abyss_inspect,"gate":abyss_gate,"mini":abyss_mini,"guardian":abyss_guard})
	Extensions.PLAN["T12"]={"size":Vector2i(35,35),"rooms":[],"paths":[],"marks":{},"clues":{"24,7":"王座东侧有工台标记，黑石残矿从昆仑长途运至此处。"},"hidden":{"27,7":"24,7"},"rewards":{"11,30":{"name":"裂隙工人的供氧备灯","silver":25,"item":"oil","qty":3},"10,17":{"name":"中层闸工物资柜","silver":25,"item":"food","qty":4},"30,7":{"name":"归墟深层暗匣","silver":40,"item":"oil","qty":5}}}
static func abyss_inspect(tile:String,s:Dictionary)->String:
	match tile:
		"A":s.clues.A=true;s["line"]=true;return "深海裂隙下方水压极高，固定引线；配重需停在第二刻。"
		"R":
			if not s.clues.get("A",false):return "须先读水压刻尺。"
			s.clues.R=true;s.heat=true;return "解开压闸上的旧绳，配重可校到第二刻。"
		"V":
			if not s.heat:return "先解旧压绳。"
			s.position=posmod(int(s.position)+1,3);s["bridge"]=false
			return "配重第%d刻；第二刻与压闸同高。"%s.position
		"F":
			if not s.heat or int(s.position)!=2:return "配重尚未对齐，裂隙桥不能落下。"
			s["bridge"]=true;return "裂隙桥已落在实处，可进入第二层气龛。"
		"X":
			if not s.get("bridge",false):return "须先跨过稳定的裂隙桥。"
			var rings:Dictionary=s.get("rings",{});rings.X=true;s["rings"]=rings;return "第一压力环分离旧工台水线。"
		"Y":
			var rings:Dictionary=s.get("rings",{})
			if not rings.get("X",false):return "先分离第一压力环。"
			rings.Y=true;s["rings"]=rings;return "第二压力环分出新锁印。"
		"Q":
			if not s.get("rings",{}).get("Y",false):return "须先分开前两环。"
			s.q=true;return "辨明旧回声和现世船行锁印：不是同一时刻。"
		"Z":
			var rings:Dictionary=s.get("rings",{})
			if not rings.get("Y",false) or not s.e or not s.q:return "第三环须具备前两环与实证。"
			rings.Z=true;s["rings"]=rings;s.vent=true;return "三环分离，真实潜水逃生水道开通。"
	return "这里的压力已经有记录。"
static func abyss_gate(s:Dictionary)->bool:return bool(s.get("bridge",false)) and bool(s.vent) and s.get("rings",{}).size()==3
static func abyss_mini(s:Dictionary)->bool:return bool(s.get("bridge",false))
static func abyss_guard(s:Dictionary)->bool:return abyss_gate(s) and bool(s.e) and bool(s.q)

```

## `project/south_story.gd`

```gdscript
extends RefCounted
class_name SouthStory
## Volume II introduction. Save IDs are immutable and stored in existing schema 3.
const RECORD_ID:="V2_SOUTH"
const STAGES:=["V2_BILL","V2_LETTER","V2_ARRIVED","V2_BOWL"]
static func eligible(game)->bool:
	return game.hearing.result in ["G01","G02","G03","G04"] and game.world_flags.get("ENDING","")==game.hearing.result and game.world_flags.get("POSTGAME",false)
static func state(game)->Dictionary:
	var v=game.extension_records.get(RECORD_ID,{})
	return v if v is Dictionary else {}
static func stage(game)->int:
	return clampi(int(state(game).get("stage",0)),0,4)
static func step(game,kind:String)->bool:
	if not eligible(game) or game.surface!="town":return false
	var s:=state(game).duplicate(true)
	var old:=stage(game)
	var wanted:=STAGES.find(kind)
	if wanted<0 or old!=wanted:return false
	s["stage"]=old+1
	if old==0:s["first_ending"]=game.hearing.result
	s["ledger"]="南方船行购九扇门的旧账单"
	if old>=1:s["letter"]="白芦事后三个月，南方渔村来信"
	if old>=2:s["port"]="九饭渡"
	if old>=3:
		s["bowl"]="下次别送饭了，送一把锯子。"
		game.world_flags["V2_OPEN"]=true
	game.extension_records[RECORD_ID]=s
	game.world_flags[kind]=true
	return true
static func title(game)->String:
	return ["南海鬼船 · 旧账单","南海鬼船 · 三个月后","南海鬼船 · 渔村来信","南海鬼船 · 九饭渡","南海鬼船 · 碗底的新字"][stage(game)]
static func lines(game)->Array:
	match stage(game):
		0:return ["在听瓦斋旧账册的末页，发现一笔海船的买卖。","九扇门，去往南方；账单比白芦镇的旧事更早。","不必改动此前的听案决定。"]
		1:return ["白芦事后三个月，沈砚收到南方渔村求助信。","每逢初一、十五，九份饭被沉到旧船海域。","七百年都平静，直到上个月。"]
		2:return ["第九份饭不见了，瓷碗却漂回了海面。","村里有人守在渡口，愿当面说出所见。","沿水路前往南方渔村。"]
		3:return ["九饭渡，潮气从旧码头的木桩间升起。","船娘把第九只碗递来，碗底的刀痕是新的。","锈蚀旧字旁，竟有一行刚刻下的求救。"]
		_:return ["「下次别送饭了，送一把锯子。」","这不像七百年前留在石头里的声音。","先记下瓷碗与船行账单；古船沉没处仍可追查。"]
static func action(game)->String:
	var i:=stage(game)
	return "" if i>=4 else STAGES[i]
static func label(game)->String:
	return ["翻看旧账单","拆读渔村来信","乘船南下","查看第九只瓷碗","笔录已收录"][stage(game)]
static func claim_departure(game)->bool:
	if not eligible(game) or game.surface!="town" or stage(game)!=4 or game.world_flags.get("V2_DEPARTURE_KIT",false):return false
	game.party.silver+=80
	game.party.lamp=80
	game.party.add_loot("oil",4)
	game.party.add_loot("food",6)
	game.party.add_loot("bandage",2)
	game.world_flags["V2_DEPARTURE_KIT"]=true
	return true

```

## `project/tomb_extensions.gd`

```gdscript
extends RefCounted
class_name TombExtensions
## Hand-authored lateral galleries. Existing coordinates are preserved for all saved main routes.
static var PLAN:Dictionary={
	"T01":{
		"size":Vector2i(27,25),
		"rooms":[Rect2i(18,3,7,5),Rect2i(18,9,7,4),Rect2i(17,16,8,7),Rect2i(5,19,9,4)],
		"paths":[Rect2i(13,5,6,1),Rect2i(21,7,1,3),Rect2i(11,15,14,1),Rect2i(11,16,1,4)],
		"marks":{"19,5":"P","21,8":"h","22,10":"r","14,15":"w","19,18":"t","22,20":"r","7,20":"P","11,21":"r"},
		"clues":{"19,5":"敲开风化灯座，墙后的旧水工值房显出门缝。","7,20":"旧水工拓记指出备用石板，下方没有刀槽。"},
		"rewards":{"22,10":{"name":"值房工钱盒","silver":14,"item":"oil","qty":2},"22,20":{"name":"退水器具柜","silver":11,"item":"bandage","qty":2},"11,21":{"name":"干燥休息龛","silver":7,"item":"food","qty":4}},
		"hidden":{"21,8":"19,5"},
		"water_door":"14,15"
	},
	"T02":{
		"size":Vector2i(29,25),
		"rooms":[Rect2i(17,11,9,5),Rect2i(17,3,9,5),Rect2i(5,19,9,4),Rect2i(18,19,8,4)],
		"paths":[Rect2i(11,13,7,1),Rect2i(21,7,1,5),Rect2i(7,15,1,5),Rect2i(22,15,1,5)],
		"marks":{"19,13":"P","21,9":"h","24,5":"r","22,17":"w","24,21":"r","22,13":"t","7,21":"P","11,22":"r"},
		"clues":{"19,13":"白粉显出暗匣轨道，须将中轴停在第二格。","7,21":"工匠刻下回程记号，外街不随中轴移动。"},
		"rewards":{"24,5":{"name":"内街检修匣","silver":18,"item":"oil","qty":2},"24,21":{"name":"停机工料柜","silver":14,"item":"bandage","qty":2},"11,22":{"name":"工棚口粮","silver":10,"item":"food","qty":4}},
		"hidden":{"21,9":"19,13"},"water_door":"22,17","required_clue":"19,13"
	},
	"T03":{
		"size":Vector2i(30,26),
		"rooms":[Rect2i(17,11,10,5),Rect2i(17,3,10,5),Rect2i(4,19,11,5),Rect2i(18,19,9,5)],
		"paths":[Rect2i(11,13,7,1),Rect2i(20,7,1,5),Rect2i(7,15,1,5),Rect2i(21,15,1,5)],
		"marks":{"20,13":"P","20,9":"h","24,5":"r","21,17":"w","24,21":"r","19,14":"t","22,13":"~","23,13":"~","24,13":"~","7,21":"P","12,22":"r"},
		"clues":{"20,13":"药柜背后的蜡印显出密室，先引暖流并打开低风道。","7,21":"白穗下有旧药法，谨慎保存可用物资。"},
		"rewards":{"24,5":{"name":"医官密室清露柜","silver":16,"item":"bandage","qty":3},"24,21":{"name":"温洞药罐","silver":13,"item":"oil","qty":2},"12,22":{"name":"药谷休息龛","silver":9,"item":"food","qty":5}},
		"hidden":{"20,9":"20,13"},"water_door":"21,17","required_clue":"20,13"
	},
	"T04":{
		"size":Vector2i(31,25),
		"rooms":[Rect2i(18,11,11,4),Rect2i(20,2,9,5),Rect2i(4,19,10,4),Rect2i(19,19,9,4)],
		"paths":[Rect2i(11,13,8,1),Rect2i(24,6,1,6),Rect2i(7,15,1,5),Rect2i(22,14,1,6)],
		"marks":{"20,12":"P","24,8":"h","25,4":"r","22,16":"w","25,20":"r","24,13":"t","7,20":"P","11,21":"r"},
		"clues":{"20,12":"旧底片边缘的反字对准第一光框，识破暗镜通道。","7,20":"保管人把背影贴在镜背，纸角朝向真实出口。"},
		"rewards":{"25,4":{"name":"影库检修灯盒","silver":18,"item":"oil","qty":2},"25,20":{"name":"照片修复台","silver":14,"item":"bandage","qty":2},"11,21":{"name":"保管人行李","silver":9,"item":"food","qty":4}},
		"hidden":{"24,8":"20,12"},"water_door":"22,16","required_clue":"20,12"
	},
	"T05":{
		"size":Vector2i(28,28),
		"rooms":[Rect2i(17,11,9,4),Rect2i(19,3,7,5),Rect2i(18,20,8,6),Rect2i(4,20,10,5)],
		"paths":[Rect2i(11,13,7,1),Rect2i(22,7,1,5),Rect2i(22,14,1,7),Rect2i(7,15,1,6)],
		"marks":{"20,12":"P","22,9":"h","23,4":"r","22,17":"w","24,23":"r","22,19":"t","7,21":"P","11,23":"r"},
		"clues":{"20,12":"风旗停稳，外索暗扣与检修架在同一侧。","7,21":"鞋印在托管箱前停下，轻装路线可安全往返。"},
		"rewards":{"23,4":{"name":"外梁工具箱","silver":19,"item":"bandage","qty":2},"24,23":{"name":"配重靴检修柜","silver":15,"item":"oil","qty":2},"11,23":{"name":"桥工休憩粮","silver":10,"item":"food","qty":4}},
		"hidden":{"22,9":"20,12"},"water_door":"22,17","required_clue":"20,12"
	},
	"T06":{
		"size":Vector2i(32,27),
		"rooms":[Rect2i(18,11,12,5),Rect2i(20,2,10,6),Rect2i(5,20,11,5),Rect2i(20,20,10,5)],
		"paths":[Rect2i(11,13,8,1),Rect2i(25,7,1,5),Rect2i(25,15,1,6),Rect2i(7,15,1,6)],
		"marks":{"21,13":"P","25,9":"h","27,4":"r","25,17":"w","27,23":"r","23,14":"t","7,22":"P","13,23":"r"},
		"clues":{"21,13":"空凳与工牌编号不同；读退拍尺才可解开功役库。","7,22":"落锤边缘有逃生刻记，刚砸过的位置可走。"},
		"rewards":{"27,4":{"name":"旧役工料柜","silver":20,"item":"bandage","qty":3},"27,23":{"name":"听案桌备灯","silver":18,"item":"oil","qty":3},"13,23":{"name":"外殿干粮","silver":11,"item":"food","qty":5}},
		"hidden":{"25,9":"21,13"},"water_door":"25,17","required_clue":"21,13"
	},
	"T01_REVISIT":{
		"size":Vector2i(26,24),
		"rooms":[Rect2i(17,8,7,5),Rect2i(17,2,7,4),Rect2i(6,19,8,3),Rect2i(17,18,7,4)],
		"paths":[Rect2i(11,9,7,1),Rect2i(20,5,1,4),Rect2i(20,12,1,7),Rect2i(7,15,1,5)],
		"marks":{"18,9":"P","20,7":"h","22,3":"r","20,15":"w","22,20":"r","19,10":"t","7,20":"P","11,20":"r"},
		"clues":{"18,9":"泄压后的检修窗留着两条不同的划线。","7,20":"陆荷的篓把与沈鹤年的工票分别收存，勿混作一份。"},
		"rewards":{"22,3":{"name":"旧闸匠工具匣","silver":12,"item":"bandage","qty":2},"22,20":{"name":"干燥递筒柜","silver":13,"item":"oil","qty":2},"11,20":{"name":"检修龛备用粮","silver":7,"item":"food","qty":3}},
		"hidden":{"20,7":"18,9"},"water_door":"20,15","required_clue":"18,9"
	}
}
static func build(id:String,base:Array)->Array:
	if not PLAN.has(id):return base.duplicate()
	var plan:Dictionary=PLAN[id]
	var size:Vector2i=plan.size
	var rows:Array=[]
	for y in range(size.y):
		var row:Array=[]
		for x in range(size.x):row.append("#")
		rows.append(row)
	for y in range(base.size()):
		for x in range(base[y].length()):rows[y][x]=base[y].substr(x,1)
	for rect in plan.rooms+plan.paths:
		for y in range(rect.position.y,rect.end.y):
			for x in range(rect.position.x,rect.end.x):
				if rows[y][x]=="#":rows[y][x]="."
	for key in plan.marks:
		var xy:PackedStringArray=key.split(",")
		rows[int(xy[1])][int(xy[0])]=plan.marks[key]
	var result:Array=[]
	for row in rows:result.append("".join(row))
	return result
static func key(c:Vector2i)->String:return "%d,%d"%[c.x,c.y]
static func branch(state:Dictionary)->Dictionary:
	if not state.has("branch"):state.branch={"clues":{},"loot":{},"traps":{}}
	return state.branch
static func passable(id:String,t:String,c:Vector2i,state:Dictionary)->bool:
	if t=="h":
		var clue:String=PLAN[id].hidden.get(key(c),"")
		var found:bool=bool(branch(state).clues.get(clue,false))
		if id=="T08":return found and int(state.get("position",0))==0 and state.get("offerings",[]).size()==3
		if id=="T02":return found and int(state.get("position",0))==2
		if id=="T03":return found and bool(state.get("heat",false)) and bool(state.get("vent",false))
		if id=="T04":return found and int(state.get("position",0))==1
		if id=="T05":return found and bool(state.get("vent",false)) and bool(state.get("clues",{}).get("R",false))
		if id=="T06":return found and bool(state.get("clues",{}).get("R",false)) and bool(state.get("heat",false))
		if id=="T01_REVISIT":return found and bool(state.get("pressure",false))
		return found
	if t=="w":
		if id=="T07":return bool(state.get("vent",false))
		if id=="T02":return int(state.get("position",0))==2 and bool(branch(state).clues.get(PLAN[id].required_clue,false))
		if id=="T03":return bool(state.get("heat",false)) and bool(state.get("vent",false))
		if id=="T04":return bool(state.get("q",false))
		if id=="T05":return bool(state.get("vent",false)) and bool(state.get("q",false))
		if id=="T06":return state.get("tracks",{}).size()==3
		if id=="T01_REVISIT":return bool(state.get("basket",false))
		return bool(state.get("sluice_drained",false))
	return true
static func clue(id:String,c:Vector2i,state:Dictionary)->String:
	var b:=branch(state);var k:=key(c)
	if not PLAN[id].clues.has(k):return "这里没有可辨认的线索。"
	b.clues[k]=true;return PLAN[id].clues[k]
static func loot(id:String,c:Vector2i,state:Dictionary,p)->String:
	var k:=key(c);var table:Dictionary=PLAN[id].rewards
	if not table.has(k):return "这里没有遗物。"
	var b:=branch(state);var spec:Dictionary=table[k]
	var entry:Dictionary=b.loot.get(k,{"coins":false,"left":int(spec.qty)})
	var coins:=0
	if not entry.coins:
		coins=int(spec.silver);p.silver+=coins;entry.coins=true
	var taken:int=p.add_loot(spec.item,int(entry.left))
	entry.left-=taken;b.loot[k]=entry
	if coins==0 and taken==0:return spec.name+"：已查探或行囊空间不足。"
	return "%s：银元+%d，物资+%d，余%d。"%[spec.name,coins,taken,entry.left]

```

## `project/touch_router.gd`

```gdscript
extends RefCounted
class_name LanternTouch
## One real pointer, one release. Mouse and touch are never synthesized twice.
var pointer:int=-1
var mouse:bool=false
var start:=Vector2.ZERO
var ctx:String=""
var cancelled:bool=false
const MAX_DRAG:=24.0
func clear()->void:
	pointer=-1;mouse=false;cancelled=false;ctx=""
func take(ev:InputEvent,current:String):
	if ev is InputEventScreenTouch:
		if ev.pressed:
			if pointer<0 and not mouse:
				pointer=ev.index;start=ev.position;ctx=current;cancelled=false
			return null
		if ev.index!=pointer:return null
		var ok:bool=not cancelled and ctx==current and ev.position.distance_to(start)<MAX_DRAG
		var pos:Vector2=ev.position;clear()
		return pos if ok else null
	if ev is InputEventScreenDrag and ev.index==pointer:
		if ev.position.distance_to(start)>=MAX_DRAG:cancelled=true
	elif ev is InputEventMouseButton and ev.button_index==MOUSE_BUTTON_LEFT:
		if ev.pressed:
			if pointer<0 and not mouse:mouse=true;start=ev.position;ctx=current;cancelled=false
		elif mouse:
			var ok:bool=not cancelled and ctx==current and ev.position.distance_to(start)<MAX_DRAG
			var pos:Vector2=ev.position;clear()
			return pos if ok else null
	elif ev is InputEventMouseMotion and mouse and ev.position.distance_to(start)>=MAX_DRAG:
		cancelled=true
	return null

```
