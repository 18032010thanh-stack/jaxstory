"""Opt-in cast for new work. Released episodes keep their own stage.actor."""
def actor(who, m, *args, **kwargs):
    if who in ("a", "b", "father_new", "lead_m", "lead_f"):
        from .AI1.cast.actors import actor as draw
    else:
        from stage import actor as draw
    return draw(who, m, *args, **kwargs)
