def theme(request):
    value = request.COOKIES.get("theme", "")
    if value not in ["light", "dark"]:
        value = ""
    return {"theme": value}


def role(request):
    user = request.user
    if not user.is_authenticated:
        return {"role": "visitor"}
    profile = getattr(user, "profile", None)
    if profile is not None:
        return {"role": profile.role}
    if user.is_staff:
        return {"role": "admin"}
    return {"role": "visitor"}
