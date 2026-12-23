"""Draft an editable, timed outline. A draft does not change any render request."""
import argparse
from story import compile_story,save,Path
ARCS={
 'last_subscriber':[
 ('hook','subscriber_goal failed_popper'),
 ('setback','rivals_laugh ziggy_phone unsubscribe warning jax_cries'),
 ('witness','street_walk doorway_view'),
 ('decision','enter_house approach_jax stand_up'),
 ('payoff','theo_subscribes ace_subscribes victory_jump share_channel jax_waits subscribe_loading live_reveal popper_finale')],
 'unexpected_guest':[
 ('hook','press_line award_pose diamond_closeup'),
 ('setback','subscriber_goal failed_popper rivals_laugh ziggy_phone unsubscribe warning jax_cries'),
 ('witness','street_walk doorway_view creator_phone'),
 ('conflict','rivals_turn run_to_door raise_phones shake_head dropped_phones'),
 ('decision','enter_house approach_jax stand_up theo_reacts'),
 ('payoff','theo_subscribes ace_subscribes victory_jump share_channel jax_waits subscribe_loading live_reveal rivals_shocked apology_bow popper_finale')]}
def draft(arc,goal):
    if goal<3:raise ValueError('Goal must leave room for two earlier counts.')
    beats=ARCS[arc]
    recipe=compile_story([s for _,keys in beats for s in keys.split()])
    recipe.update(status='outline',goal=goal,language='en',title=f'Will Jax reach {goal:,} subscribers?',
                  music='royalty_funk_082',dialogue=False,continuity_checks=[])
    prior=None
    for s,beat in zip(recipe['shots'],[beat for beat,keys in beats for _ in keys.split()]):
        s['beat']=beat
        if prior and prior!=s['source_frame']:recipe['continuity_checks'].append(s['frames'][0])
        prior=s['source_frame']+s['frames'][1]-s['frames'][0]
        if s['template']=='subscriber_goal':s['parameters']['overlay']['heading']=recipe['title']
        if s['template']=='subscribe_loading':
            recipe['click_run']=[s['frames'][1]-43,s['frames'][1]]
    recipe['adapt_before_render']=['Replace the source goal, screen values and props in the episode adapter.',
      'Stage entrances, exits and contacts at each flagged cut. Retain fixed cast and costume.',
      'Move audio cues to new frame offsets and verify the new episode clock.']
    return recipe
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('arc',choices=list(ARCS))
    cli.add_argument('--goal',type=int,required=True)
    cli.add_argument('--out',type=Path,required=True)
    a=cli.parse_args()
    save(a.out,draft(a.arc,a.goal))
