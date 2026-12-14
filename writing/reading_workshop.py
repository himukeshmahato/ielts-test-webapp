"""Authenticated micro-reading practice and evidence-based answer checking."""
import json
from django.contrib.auth.decorators import login_required
from django.http import Http404, JsonResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST
from .reading_micro import BY_KEY, GROUPS, SKILLS, exercises, get_exercise, check_answer


def workshop_url(key=None, ident=None):
    url=reverse("reading_workshop")
    if key: url+="?skill="+key
    if ident: url+="&exercise="+ident
    return url


@login_required
@never_cache
def workshop(request):
    key=request.GET.get("skill","")
    ident=request.GET.get("exercise","")
    skill=BY_KEY.get(key)
    if (key and not skill) or (ident and not skill):
        raise Http404("Unknown reading skill.")
    cards=[dict(s,count=len(exercises(s["key"])),url=workshop_url(s["key"])) for s in SKILLS]
    groups=[{"name":g,"cards":[c for c in cards if c["group"]==g]} for g in GROUPS]
    items=exercises(key) if skill else ()
    item=get_exercise(key,ident) if ident else None
    if ident and not item:
        raise Http404("Unknown reading exercise.")
    listing=[dict(id=x["id"],title=x["title"],source=x["source"],part=x["part"],level=x["level"],
                  number=i,url=workshop_url(key,x["id"])) for i,x in enumerate(items,1)]
    pos=next((i for i,x in enumerate(listing) if x["id"]==ident),None)
    paragraphs=[{"letter":chr(65+i),"index":i,"text":p} for i,p in enumerate(item["paragraphs"])] if item else []
    data={"user":request.user.pk,"key":key,"exercise":ident,"title":item["title"] if item else "",
          "review_url":reverse("reading_workshop_check"),"home_url":reverse("reading_workshop"),
          "cards":[{"key":c["key"],"title":c["title"],"count":c["count"]} for c in cards]}
    if item:
        data.update(mode=item["mode"],paragraph_count=len(paragraphs),seconds=120 if item["level"]=="short" else 180)
    return render(request,"writing/reading_workshop.html",{
        "skill":skill,"groups":groups,"cards":cards,"item":item,"listing":listing,"paragraphs":paragraphs,
        "position":pos+1 if pos is not None else 0,
        "previous":listing[pos-1] if pos is not None and pos>0 else None,
        "following":listing[pos+1] if pos is not None and pos+1<len(listing) else None,
        "total":sum(c["count"] for c in cards),"data":data})


@login_required
@never_cache
@require_POST
def check(request):
    if len(request.body)>12000:
        return JsonResponse({"error":"Response too large."},status=400)
    try:
        body=json.loads(request.body)
    except (ValueError,TypeError):
        return JsonResponse({"error":"Invalid request."},status=400)
    if not isinstance(body,dict):
        return JsonResponse({"error":"Invalid request."},status=400)
    key,ident,value=body.get("skill"),body.get("exercise"),body.get("answer")
    marked=body.get("marked",[])
    if not isinstance(key,str) or not isinstance(ident,str):
        return JsonResponse({"error":"Choose an exercise."},status=400)
    item=get_exercise(key,ident)
    if not item:
        return JsonResponse({"error":"Unknown exercise."},status=404)
    if not isinstance(marked,list) or len(marked)>len(item["paragraphs"]) or not all(type(i) is int and 0<=i<len(item["paragraphs"]) for i in marked) or len(set(marked))!=len(marked):
        return JsonResponse({"error":"Invalid evidence selection."},status=400)
    options={o["value"]:o["label"] for o in item["options"]}
    if item["mode"]=="multi":
        if not isinstance(value,list) or len(value)!=2 or not all(isinstance(x,str) and x in options for x in value) or len(set(value))!=2:
            return JsonResponse({"error":"Choose exactly two different answers."},status=400)
    elif not isinstance(value,str) or not value.strip() or len(value)>500:
        return JsonResponse({"error":"Enter or select an answer first."},status=400)
    elif item["mode"]=="choice" and value not in options:
        return JsonResponse({"error":"Select an available answer."},status=400)
    result=check_answer(item,value,marked)
    result.update(answer=[options.get(a,a) for a in item["answer"]],answer_values=item["answer"],
                  explanation=item["explanation"],evidence=item["evidence"],
                  evidence_labels=[chr(65+i) for i in item["evidence"]],
                  missing_information=not item["evidence"] and item["answer"]==["NOT GIVEN"])
    return JsonResponse({"result":result})
