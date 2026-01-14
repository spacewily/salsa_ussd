from django.shortcuts import render

# Create your views here.
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse, JsonResponse
from django.utils import timezone
from datetime import timedelta
from .models import User, State, Venue, Event, Subscription

def format_event(e: Event):
    dt = timezone.localtime(e.start_datetime).strftime("%a %d %b, %I:%M %p")
    special = " [Special]" if e.is_special else ""
    return f"{e.title}{special}\n{e.venue.name} — {e.venue.address}\n{dt}"

@csrf_exempt
def ussd_handler(request):
    # Expecting POST: sessionId, serviceCode, phoneNumber, text
    phone = request.POST.get("phoneNumber", "")
    text = request.POST.get("text", "")
    user, _ = User.objects.get_or_create(msisdn=phone)

    parts = [p for p in text.split("*") if p]
    level = len(parts)

    if level == 0:
        menu = "CON Salsa Scene\n1. Find venues\n2. Special events\n3. Register / Notifications\n4. News"
        return HttpResponse(menu, content_type="text/plain")

    choice1 = parts[0]

    # 1. Find venues -> states
    if choice1 == "1":
        states = list(State.objects.order_by("name"))
        if level == 1:
            menu = "CON Select state:\n" + "\n".join([f"{i+1}. {s.name}" for i, s in enumerate(states)]) + "\n0. Back\n00. Home"
            return HttpResponse(menu, content_type="text/plain")
        elif level == 2:
            try:
                idx = int(parts[1]) - 1
                if idx < 0 or idx >= len(states):
                    raise ValueError
            except ValueError:
                return HttpResponse("CON Invalid choice\n0. Back\n00. Home", content_type="text/plain")
            state = states[idx]
            venues = list(Venue.objects.filter(state=state).order_by("name"))
            if not venues:
                return HttpResponse("CON No venues yet in this state.\n0. Back\n00. Home", content_type="text/plain")
            menu = "CON Select venue:\n" + "\n".join([f"{i+1}. {v.name}" for i, v in enumerate(venues)]) + "\n0. Back\n00. Home"
            return HttpResponse(menu, content_type="text/plain")
        elif level == 3:
            try:
                state_idx = int(parts[1]) - 1
                venue_idx = int(parts[2]) - 1
                state = states[state_idx]
                venues = list(Venue.objects.filter(state=state).order_by("name"))
                venue = venues[venue_idx]
            except Exception:
                return HttpResponse("CON Invalid venue\n0. Back\n00. Home", content_type="text/plain")
            upcoming = (
                Event.objects.filter(venue=venue, start_datetime__gte=timezone.now())
                .order_by("start_datetime")[:5]
            )
            if not upcoming:
                return HttpResponse(f"END No upcoming events at {venue.name}. Check back soon.", content_type="text/plain")
            body = "\n\n".join([format_event(e) for e in upcoming])
            return HttpResponse(f"END Upcoming at {venue.name}:\n{body}", content_type="text/plain")

    # 2. Special events (next 14 days)
    if choice1 == "2":
        window_end = timezone.now() + timedelta(days=14)
        upcoming = (
            Event.objects.filter(is_special=True, start_datetime__gte=timezone.now(), start_datetime__lte=window_end)
            .order_by("start_datetime")[:10]
        )
        if not upcoming:
            return HttpResponse("END No special events in the next two weeks.", content_type="text/plain")
        body = "\n\n".join([format_event(e) for e in upcoming])
        return HttpResponse(f"END Specials (14 days):\n{body}", content_type="text/plain")

    # 3. Register / Notifications
    if choice1 == "3":
        if level == 1:
            menu = "CON Notifications:\n1. Register\n2. Subscribe to your state\n3. Unsubscribe\n0. Back\n00. Home"
            return HttpResponse(menu, content_type="text/plain")
        elif level == 2:
            sub_choice = parts[1]
            if sub_choice == "1":
                user.is_verified = True
                user.save()
                return HttpResponse("CON Registered. Add your city:\nEnter city name", content_type="text/plain")
            if sub_choice == "2":
                states = list(State.objects.order_by("name"))
                menu = "CON Select state to subscribe:\n" + "\n".join([f"{i+1}. {s.name}" for i, s in enumerate(states)]) + "\n0. Back\n00. Home"
                return HttpResponse(menu, content_type="text/plain")
            if sub_choice == "3":
                Subscription.objects.filter(user=user).delete()
                return HttpResponse("END Unsubscribed from all notifications.", content_type="text/plain")
            return HttpResponse("CON Invalid choice\n0. Back\n00. Home", content_type="text/plain")
        elif level == 3:
            sub_choice = parts[1]
            if sub_choice == "1":
                city = parts[2].strip()
                user.city = city
                user.save()
                return HttpResponse("END Registration updated. You'll receive relevant updates.", content_type="text/plain")
            if sub_choice == "2":
                states = list(State.objects.order_by("name"))
                try:
                    idx = int(parts[2]) - 1
                    if idx < 0 or idx >= len(states):
                        raise ValueError
                except ValueError:
                    return HttpResponse("CON Invalid state\n0. Back\n00. Home", content_type="text/plain")
                Subscription.objects.get_or_create(user=user, state=states[idx], venue=None, defaults={"types": "events,news"})
                return HttpResponse(f"END Subscribed to {states[idx].name} updates.", content_type="text/plain")
            return HttpResponse("END Done.", content_type="text/plain")

    # 4. News
    if choice1 == "4":
        recent = (
            Event.objects.filter(start_datetime__gte=timezone.now() - timedelta(days=7))
            .order_by("-start_datetime")[:5]
        )
        if not recent:
            return HttpResponse("END No recent news.", content_type="text/plain")
        body = "\n\n".join([f"{e.title} — {e.venue.name} ({timezone.localtime(e.start_datetime).strftime('%d %b')})" for e in recent])
        return HttpResponse(f"END Latest:\n{body}", content_type="text/plain")

    return HttpResponse("END Thank you.", content_type="text/plain")

# Optional: simple web JSON for news
def news_view(request):
    recent = Event.objects.filter(start_datetime__gte=timezone.now() - timedelta(days=7)).order_by("-start_datetime")[:5]
    return JsonResponse([{
        "title": e.title,
        "venue": e.venue.name,
        "start": timezone.localtime(e.start_datetime).isoformat()
    } for e in recent], safe=False)