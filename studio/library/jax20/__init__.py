"""AI1 appearance for all new work. Released episodes keep their own stage.actor."""
def actor(who, m, *args, **kwargs):
    if who in ("a", "b", "father_new", "lead_m", "lead_f"):
        if kwargs.get('outfit') is not None:
            from .AI1.cast.actors import SKINS
            if kwargs['outfit'] != SKINS[who]:
                raise ValueError('Keep the approved AI1 outfit for '+who)
        from .AI1.cast.actors import actor as draw
    else:
        from stage import actor as draw
    return draw(who, m, *args, **kwargs)
