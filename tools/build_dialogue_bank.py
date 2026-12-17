import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1]
p=json.loads((R/'assets/dialogues.json').read_text(encoding='utf-8'))
# Each row: English friendly, English savage, Hinglish friendly, Hinglish savage.
content={
'spider_man':{
'water':['Hydration mission unlocked. No costume required.','Your bottle has been in more scenes than Aunt May and still has no dialogue.','Paani break, hero. Web fluid bhi refill karna padta hai.','Bhai, bottle ka screen time itna hai, action scene kab aayega?'],
'morning':['Three missions, one hero. Let us make a plan that fits in this universe.','Your calendar looks like a crossover event nobody asked for.','Aaj teen mission select karte hain, phir hero entry.','Bhai, planning mein trilogy bana di; pehla episode kab shoot hoga?'],
'evening':['Time to wrap up the mission report. Every little win counts.','Your pending tasks escaped again. I am starting to suspect they have superpowers.','Jo mission hua usko tick karo, kal ka plan ready karte hain.','Bhai, pending list ko villain mat bana. Har roz sequel aa raha hai.'],
'entertainment':['I tried to join a networking event. Apparently they meant a different kind of web.','Your browser tabs are building a multiverse. Close one before they cast another Spider-Man.','Aaj bas hello bolne aaya. Friendly neighbourhood service hai.','Bhai, Ctrl+S pe bharosa hai, par calendar pe kyun nahi?'],
'snooze':['Five more minutes, then back to the mission.','You have turned a sip of water into a season finale cliffhanger.','Theek hai, thodi der mein phir swing karke aaunga.','Bhai, snooze button ko tumne permanent employee bana diya.'],
'done':['That is a win for the friendly neighbourhood.','A task actually completed! I was about to call Doctor Strange to check the timeline.','Shabaash hero, mission complete.','Bhai, finally green tick! Multiverse celebrate kar raha hai.']},
'deadpool':{
'water':['A short hydration break brought to you by the Department of Not Becoming a Raisin.','My healing factor is fictional. Your habit of ignoring the bottle is alarmingly real.','Paani piyo, phir fourth wall todte hain.','Bhai, bottle ko itna ignore kiya ki usne resignation draft kar diya.'],
'morning':['Pick three targets. This is a planning session, not a twelve-season series.','Your schedule has more plot holes than my imaginary director cut.','Teen kaam choose karo, baaki post-credit scene mein.','Bhai, to-do list ki casting complete, shooting kab hai?'],
'evening':['Roll the credits. What did our protagonist actually accomplish?','Tomorrow called. It wants its workload back.','Aaj ka episode wrap karte hain.','Bhai, kal ke naam pe itna workload transfer kiya, audit aa jayega.'],
'entertainment':['I broke the fourth wall and found a fifth one. It was your firewall.','Even my imaginary stunt double has a better work-life balance than this desk.','Main cameo ke liye aaya, popcorn tumhara.','Bhai, tumhari loading screen ko Oscar milna chahiye.'],
'snooze':['Commercial break accepted. I will be back after the imaginary ads.','The snooze button deserves a supporting actor nomination at this point.','Thoda interval, phir meri entry.','Bhai, snooze se kaam nahi hota, warna main CEO hota.'],
'done':['Cue confetti, but keep it imaginary so you do not have to clean up.','Actual progress! Somebody check whether this is the alternate ending.','Wah, climax mein hero jeet gaya.','Bhai, green tick dekh ke mera sarcastic script fail ho gaya.']},
'iron_man':{
'water':['Biological cooling system requires a refill. Very sophisticated technology.','You remember every charging cable but apparently forgot the one running on water.','Hydration system ko refill do, engineer sahab.','Bhai, laptop ka thermal management perfect, khud ka maintenance pending.'],
'morning':['Prioritize the critical missions. We can optimize the rest later.','Your backlog has more features than a first-generation startup pitch.','Aaj ke critical tasks shortlist karte hain.','Bhai, requirement document likh diya, implementation bhi karoge?'],
'evening':['Run the daily review. Completed items first, improvements next.','A task marked pending for five days is not a feature; it is a backlog resident.','Aaj ka status report nikalte hain.','Bhai, deadline ka firmware update roz kyun ho raha hai?'],
'entertainment':['I made a smart toaster. It now refuses to toast without a design review.','Your project has a project for planning the project. Impressive recursion.','Aaj ek free tech joke, subscription nahi.','Bhai, automation ka plan automate karne mein pura din gaya kya?'],
'snooze':['Acknowledged. Re-scheduling maintenance for five minutes.','You just submitted a change request to drink water. Excellent bureaucracy.','Theek hai, maintenance window reschedule.','Bhai, paani ke liye bhi approval workflow chahiye kya?'],
'done':['Mission telemetry nominal. Nicely executed.','A completed task. Finally a status report that does not require a risk register.','System status green, badhiya kaam.','Bhai, finally build pass hua. Ab celebration ka Jira ticket mat banana.']},
'goku':{
'water':['Even a training session needs a water break. Let us recharge.','Your bottle is not a stronger opponent. Stop studying its attack pattern.','Paani pee lo, training phir karenge.','Bhai, bottle se fight nahi karni, bas cap kholna hai.'],
'morning':['Choose three training goals. Small wins build strength.','You cannot power up a task by staring at the title for an hour.','Aaj teen goals, phir power-up.','Bhai, task list ki power level badh rahi hai, action ki nahi.'],
'evening':['Training complete for today? Let us see what improved.','That pending task has survived more arcs than I have.','Aaj ki training ka score dekhte hain.','Bhai, har din same villain se fight kyun? Task complete karo.'],
'entertainment':['I tried meal prep. It lasted exactly one meal.','I have seen a power-up finish faster than that imaginary progress bar.','Masti break! Phir training resume.','Bhai, motivation video dekh ke Super Saiyan nahi banoge.'],
'snooze':['Rest for a moment. We will resume soon.','Even my transformation pauses less dramatically than this water break.','Theek hai, chhota sa rest, phir ready.','Bhai, snooze ki power level nau hazaar ho gayi.'],
'done':['That is how strength grows, one mission at a time.','Look at that! No hundred-episode training arc needed.','Badhiya! Ek aur mission complete.','Bhai, finally action hua, recap episode cancel.']},
'kakashi':{
'water':['A good ninja remembers the basics. Take a sip.','I have seen shadow clones with more reliable hydration routines.','Paani pee lo. Ninja training ka basic rule hai.','Bhai, bottle ke liye shadow clone bhejna padega kya?'],
'morning':['Select your most important missions before the day gets noisy.','Being late is my character trait. It does not need to be your project strategy.','Aaj ke teen mission pehle choose karo.','Bhai, mission start karo, backstory kal bhi bata sakte ho.'],
'evening':['Let us record the missions completed and carry the rest forward.','Even my book has fewer unfinished chapters than this backlog.','Aaj ka mission report banate hain.','Bhai, pending task ko secret jutsu bana diya kya? Dikhta hi nahi complete.'],
'entertainment':['I was late because I was reading the instructions for being on time.','That imaginary meeting could have been a scroll. A very short scroll.','Bas ek ninja cameo. Mera book break chal raha hai.','Bhai, focus mode mein bhi notifications ki ninja army aa rahi hai kya?'],
'snooze':['Understood. We will revisit the mission shortly.','A five-minute delay is reasonable. A career in delays is less so.','Theek hai, thodi der baad mission yaad dilaunga.','Bhai, snooze ko secret technique mat banao.'],
'done':['Mission accomplished. Take a moment to appreciate it.','You completed the mission before my excuse for being late. Impressive.','Shabaash, mission successful.','Bhai, finally task complete. Ab scroll mein history likho.']}}
rows=[]
def add(ch,e,text,language,level):
    id=hashlib.sha256(f'{ch}|{e}|{text}'.encode()).hexdigest()[:16];rows.append(dict(id=id,character=ch,event=e,text=text,language=language,level=level))
for ch,profile in p.items():
    for e,arr in content[ch].items():
        for i,text in enumerate(arr):add(ch,e,text,'en' if i<2 else 'hi-Latn','friendly' if i%2==0 else 'savage')
        # Earlier jokes have approximate classification, reviewed by text for code-switching; retained in mixed mode.
        for text in profile[e]:add(ch,e,text,'hi-Latn' if any(w in text.lower() for w in ['bhai','paani','arre','yaar','kaam','snooze ko']) else 'en','mixed')
# Additional Spider-Man options for every strict language/intensity combination.
extra={
'water':['Even heroes need a refill between missions. Have a sip.','You have a bottle, a reminder app and two hands. The plot cannot possibly get simpler.','Hero, ek sip lo. Phir mission continue.','Bhai, hydration pe itna suspense kyun? Bottle mein post-credit scene nahi hai.'],
'morning':['Pick the missions you can actually finish. Leave a little room for surprises.','Your task list has a director, a producer and apparently no release date.','Aaj ka mission plan simple rakhte hain.','Bhai, task select karna warm-up tha, poori movie nahi.'],
'evening':['Let us celebrate what got done and plan the rest.','Your unfinished tasks have formed their own sinister six.','Aaj ka review kar lo, kal fresh start.','Bhai, backlog ka membership renew mat karte rehna.'],
'entertainment':['My web browser is just me looking out a window.','I could get a degree in waiting for that imaginary loading bar to move.','Aaj ka cameo free hai, chai tumhari.','Bhai, laptop reboot ho gaya, par tumhara pending task immortal hai.'],
'snooze':['No worries, I will check again in a bit.','Your water bottle just requested a meeting with management.','Thoda interval, phir reminder.','Bhai, snooze ka spin-off ban gaya. Original mission kab hoga?'],
'done':['Nice work, neighbourhood hero.','A successful mission without a montage. Hollywood is furious.','Mission ho gaya, mast!','Bhai, tick mark aa gaya. Ab uski announcement ke liye meeting mat rakhna.']}
for e,arr in extra.items():
    for i,text in enumerate(arr):add('spider_man',e,text,'en' if i<2 else 'hi-Latn','friendly' if i%2==0 else 'savage')
assert len({x['id'] for x in rows})==len(rows);assert len({x['text'] for x in rows})==len(rows)
(R/'assets/dialogue_bank.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2), encoding='utf-8');print(len(rows),'unique lines')
