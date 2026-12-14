"""Dictation catalogue, ten-sentence stages and deterministic word review."""
import json
from django.contrib.auth.decorators import login_required
from django.http import Http404, JsonResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST
from .dictation_studio import catalogue,by_id,stage_rows,check,MODES,STAGE_SIZE,sentence


@login_required
@never_cache
def studio(request):
    ident=request.GET.get("part","")
    entries=catalogue()
    entry=by_id().get(ident) if ident else None
    if ident and not entry:raise Http404("Unknown dictation part.")
    data={"user":request.user.pk,"review_url":reverse("dictation_check"),"home_url":reverse("dictation")}
    cards=[]
    for e in entries:
        cards.append({k:e[k] for k in ("id","title","part","book","test","description")}|{"count":len(e["rows"]),"stages":(len(e["rows"])+9)//10})
    stage=1;stages=0;rows=[]
    if entry:
        stages=(len(entry["rows"])+9)//10
        try:stage=int(request.GET.get("stage","1"))
        except (ValueError,TypeError):raise Http404("Invalid stage.")
        if not 1<=stage<=stages:raise Http404("Unknown stage.")
        rows=stage_rows(entry,stage)
        # The model text is needed by local TTS, but not shown before checking.
        data.update(id=ident,stage=stage,stages=stages,rows=rows,count=len(entry["rows"]))
    else:data.update(cards=cards)
    return render(request,"writing/dictation.html",{"entry":entry,"stage":stage,"stages":stages,
        "stage_numbers":range(1,stages+1),"cards":cards,"data":data,
        "previous":stage-1 if stage>1 else None,"following":stage+1 if stage<stages else None,
        "total":sum(c["count"] for c in cards),"total_stages":sum(c["stages"] for c in cards)})


@login_required
@never_cache
@require_POST
def review(request):
    if len(request.body)>12000:return JsonResponse({"error":"Response too large."},status=400)
    try:body=json.loads(request.body)
    except (ValueError,TypeError):return JsonResponse({"error":"Invalid request."},status=400)
    if not isinstance(body,dict):return JsonResponse({"error":"Invalid request."},status=400)
    ident,index,mode,answer=(body.get(k) for k in ("part","index","mode","answer"))
    if not isinstance(ident,str) or type(index) is not int or mode not in MODES or not isinstance(answer,str):
        return JsonResponse({"error":"Invalid exercise or response."},status=400)
    entry=by_id().get(ident)
    if not entry or not 0<=index<len(entry["rows"]):return JsonResponse({"error":"Unknown sentence."},status=404)
    if not answer.strip() or len(answer)>2000 or len(answer.split())>250:
        return JsonResponse({"error":"Enter or select your response first."},status=400)
    if mode=="pick" and answer not in sentence(entry,index)["options"]:
        return JsonResponse({"error":"Select one of the available words."},status=400)
    return JsonResponse({"result":check(entry,index,mode,answer)})
