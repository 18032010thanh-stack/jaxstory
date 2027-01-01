"""One explicit authorized R15 owner bright cartoon color-witness scope; inputs may only agree, never grow it."""
import sys
WITNESS_ORDINALS=(25,63,90,136)
def exact_core():
    return [[f,f] for f in WITNESS_ORDINALS]
def check_plan(plan):
    assert plan.get('fixture_test_only') is False and plan.get('backend')=='github_actions'
    assert plan.get('core')==exact_core()
    assert set(plan.get('shards',{}))=={'shard-01'}
    assert plan['shards']['shard-01']['core']==exact_core()
    assert plan['shards']['shard-01']['anchor']==WITNESS_ORDINALS[0]
def cli_args():
    return [v for f in WITNESS_ORDINALS for v in ('--only',f'{f}:{f}')]
if __name__=='__main__':
    if sys.argv[1:]!=['--runner-partition-args']:raise SystemExit(2)
    print('\n'.join(cli_args()))
