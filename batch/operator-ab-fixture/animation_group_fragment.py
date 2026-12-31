# This fragment replaces only the pinned write_still loop in a private fixture
# worker file. Native/staging validation and format normalization above stay exact.
for a,b in groups:
    out=stage/f"{a:08d}-{b:08d}"
    out.mkdir()
    f0=spec["blender_first_frame"]+a-spec["output_ordinals"][0]
    f1=spec["blender_first_frame"]+b-spec["output_ordinals"][0]
    valid_before=(scene.frame_start,scene.frame_end,scene.frame_step,scene.frame_current)
    if not valid_before[0] <= f0 <= f1 <= valid_before[1]:
        raise ValueError("animation A/B outside authored fixture scope")
    scene.frame_start=f0;scene.frame_end=f1;scene.frame_step=1
    r.filepath=str(out/"written-native_########")
    wrote=[];caught=[]
    def after_png(ctx,*_):
        # A production receipt is never recorded while a renderer writes a file.
        # Fixture only: observe real completed file writes and normalize names;
        # don't mutate cameras, light/material/alpha/RNG values or frame state.
        try:
            f=ctx.frame_current
            n=a+f-f0
            if not f0<=f<=f1 or f in wrote:
                raise ValueError("unexpected/duplicate actual animation PNG write")
            raw=Path(r.frame_path(frame=f))
            if raw.parent.resolve()!=out.resolve() or not raw.is_file() or raw.stat().st_size<=0:
                raise ValueError(f"actual animation staged file absent: {raw.name}")
            dst=out/f"render_{n:08d}.png"
            if dst.exists():
                raise ValueError("duplicate normalized actual animation filename")
            os.replace(raw,dst)
            wrote.append(f)
            print("V1_ACTUAL_FRAME",n,f,dst.stat().st_size,flush=True)
        except Exception as exc:
            caught.append(str(exc))
    bpy.app.handlers.render_write.append(after_png)
    try:
        state=bpy.ops.render.render(animation=True)
    finally:
        bpy.app.handlers.render_write.remove(after_png)
        scene.frame_start,scene.frame_end,scene.frame_step,old_frame=valid_before
        scene.frame_set(old_frame)
    if state!={"FINISHED"} or caught or wrote!=list(range(f0,f1+1)):
        raise ValueError(f"actual animation write coverage/order mismatch: {state}, {caught}, {wrote}")
    if {p.name for p in out.iterdir()}!={f"render_{n:08d}.png" for n in range(a,b+1)}:
        raise ValueError("extra/unexpected animation files")
