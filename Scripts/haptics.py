"""Optional macOS Force Touch feedback for user-driven slider changes."""
import ctypes
import sys
import time

_last_feedback = 0.0
_perform = None

if sys.platform == "darwin":
    try:
        ctypes.CDLL('/System/Library/Frameworks/AppKit.framework/AppKit')
        objc = ctypes.CDLL('/usr/lib/libobjc.A.dylib')
        objc.objc_getClass.argtypes = [ctypes.c_char_p]
        objc.objc_getClass.restype = ctypes.c_void_p
        objc.sel_registerName.argtypes = [ctypes.c_char_p]
        objc.sel_registerName.restype = ctypes.c_void_p
        send = objc.objc_msgSend
        get_object = ctypes.CFUNCTYPE(ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p)(("objc_msgSend", objc))
        send_feedback = ctypes.CFUNCTYPE(None, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_long, ctypes.c_long)(("objc_msgSend", objc))
        manager = objc.objc_getClass(b'NSHapticFeedbackManager')
        default = objc.sel_registerName(b'defaultPerformer')
        perform = objc.sel_registerName(b'performFeedbackPattern:performanceTime:')

        def _perform(pattern):
            performer = get_object(manager, default)
            if performer:
                send_feedback(performer, perform, pattern, 1)
    except (OSError, AttributeError):
        pass


def slider_tick(value=None, minimum=None, maximum=None):
    """Request a restrained tick, silently doing nothing when unavailable."""
    global _last_feedback
    from Scripts import functions
    if not getattr(getattr(functions, "setting", None), "slider_haptics", True):
        return
    now = time.monotonic()
    pattern = 1 if minimum is not None and value <= minimum else 2 if maximum is not None and value >= maximum else 0
    if _perform is not None and (pattern or now - _last_feedback >= 0.065):
        _last_feedback = now
        _perform(pattern)
