from lab.canary import StickyRouter

SESSIONS = [f"ticket-{i}" for i in range(200)]


def test_open_sessions_keep_their_bundle_when_percent_grows():
    router = StickyRouter()
    router.set_percent(5)
    before = {s: router.assign(s) for s in SESSIONS}
    assert set(before.values()) == {"canary", "stable"}
    for percent in (25, 50, 100):
        router.set_percent(percent)
        assert {s: router.assign(s) for s in SESSIONS} == before


def test_abort_drains_canary_and_sends_new_sessions_to_stable():
    router = StickyRouter()
    router.set_percent(50)
    canary = sorted(s for s in SESSIONS if router.assign(s) == "canary")
    assert router.abort() == canary
    assert router.assign(canary[0]) == "canary"  # open session finishes on its own bundle
    router.set_percent(100)
    assert router.assign("new-ticket") == "stable"
