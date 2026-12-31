"""One root-admitted bounded still retake scope. No fourth frame or whole-motion permission."""
ORDINALS=(0,49,90)
def core():
    return [[f,f]for f in ORDINALS]
if __name__=='__main__':
    for f in ORDINALS:print(f)
