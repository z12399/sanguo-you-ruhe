"""Story3/4-only isolated source extension. Never reads observed response files.

Zeros below are explicitly training-learned hypotheses, not recovered server
defaults. Predicted values are generated from the selected XML/configuration.
"""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import struct

from sanguo.game_catalog import GameCatalog
from sanguo.ordinary_context import OrdinaryContextBinder, SNAPSHOTS

ROOT = Path(__file__).resolve().parents[2]
CATALOG_SHA = 'f735306c5804f2f34438b2a918fdd9c98ccac4e34a9eb9e63b05db230b6f3019'
BINDER_SHA = '8de7a4272472a883c6d583386c625fcf741de6e15da34f59ace62c1ffcec4cd2'
ZERO_HYPOTHESIS_FIELDS = ('exp', 'bless', 'lucky', 'evolve', 'inscription', 'rune', 'skin', 'locked')


def integer(value, name, *, minimum=0, maximum=2**31-1):
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError('invalid_' + name)
    return value


def xml_integer(node, key, *, default=None, minimum=0):
    text = node.get(key)
    if text is None:
        if default is None:
            raise ValueError('missing_required_XML_' + key)
        return default
    value = int(text)
    if str(value) != text or not minimum <= value < 2**31:
        raise ValueError('unsupported_XML_integer_' + key)
    return value


class Story34Rule:
    """Only two exact profiles; new Story3/4, ordinal0, conditional ordinary route/opaque2."""
    def __init__(self, snapshot):
        if snapshot not in SNAPSHOTS:
            raise ValueError('unsupported_profile')
        for path, digest in [('src/sanguo/game_catalog.py', CATALOG_SHA),
                             ('src/sanguo/ordinary_context.py', BINDER_SHA),
                             ('src/sanguo/story_pilot_rule.py', 'f3da6a6f077d99c9742693e198be6199b543490f56ef22b56de37ab35f9bb95a'),
                             ('models/story-pilot-heldout-expectations-20261101-v1.json', '310645f57106624b4a36ba82d4a138ad43fb4709df6e108f9e23cf479328d185')]:
            if sha256((ROOT / path).read_bytes()).hexdigest() != digest:
                raise ValueError('source_module_changed')
        self.snapshot = snapshot
        self.catalog = GameCatalog(SNAPSHOTS[snapshot]['manifest'], repo_root=ROOT)
        self.binder = OrdinaryContextBinder(self.catalog, snapshot=snapshot)

    def birth(self, identifier, level, stars):
        integer(identifier, 'CardID', minimum=1)
        integer(level, 'level', minimum=1, maximum=60)
        integer(stars, 'stars', minimum=1, maximum=5)
        template = self.catalog.parameterize_card(identifier, level=level, star=stars)
        card = self.catalog.card(identifier)
        attrs = card['attributes']
        # Narrow exact-integer f32 domain: do not silently inherit the generic
        # host calculator for arbitrary floats/overflow/modifier branches.
        for key in ('AT', 'HP', 'APL', 'HPL', 'Pre'):
            if str(int(attrs[key])) != attrs[key] or not 0 <= int(attrs[key]) < 2**20:
                raise ValueError('unsupported_noninteger_or_large_stat')
        base = template['base_stats_without_skin_or_blessings']
        if any(not 0 <= value < 2**24 for value in base.values()):
            raise ValueError('unsupported_inexact_f32_integer_domain')
        if template['unresolved'] or template['sorted_skill_ids'] is None:
            raise ValueError('unresolved_configuration_birth')
        return {
            'id': identifier, 'level': level, 'stars': stars,
            'raw_Card_prediction_excluding_UID': {
                'id': identifier, 'level': level, 'stars': stars,
                **{key: 0 for key in ZERO_HYPOTHESIS_FIELDS},
                'attack': float(base['attack']), 'hp': float(base['hp'])},
            'raw_float32_bits': {key: struct.pack('<f', float(base[key])).hex() for key in ('attack', 'hp')},
            'UID': {'role': 'preserved_observed_external_identity', 'predicted_value': None,
                    'zero_is_not_replaced_with_positive_alias': True},
            'normal_false_pre_entry_birth_candidate': {
                'attack': base['attack'], 'attack_base': base['attack'], 'hp': base['hp'],
                'hp_base': base['hp'], 'max_hp': base['hp'], 'remaining_wait': base['wait'],
                'faction': int(attrs['shili']), 'evolve': 0},
            'input_star_skill_IDs': [int(x) for x in template['input_skill_ids']],
            'ordered_effective_skill_candidate': [
                {'id': int(row['id']), 'Prototype': int(row['prototype']), 'priority': row['priority'],
                 'attributes': deepcopy(row['attributes']), 'ordered_children': deepcopy(row['children'])}
                for row in sorted(template['skills'], key=lambda item: item['priority'])],
            'source': {'CardConfig': deepcopy(card['source']), 'Card_attrs': deepcopy(attrs),
                       'skill_group': template['input_vector_source'],
                       'sort_evidence': template['ordering_source']},
            'status': 'XML_config_source_candidate_with_training_zero_defaults_not_native_execution',
            'not_claimed': ['server default recovered', 'NPC player level/ownership legality',
                            'field-entry auras or phase0 live effective state', 'live effective skills observed']}

    def predict(self, *, story_id, difficulty_index, opaque_u16, route=0):
        integer(story_id, 'StoryID')
        integer(difficulty_index, 'DifficultyOrdinal')
        integer(opaque_u16, 'opaque_u16', maximum=65535)
        integer(route, 'ordinary_route', maximum=0)
        if story_id not in (3, 4) or difficulty_index != 0 or opaque_u16 != 2:
            raise ValueError('outside_predeclared_Story3_4_domain')
        binding = self.binder.bind(route=0, story_id=story_id, difficulty_index=difficulty_index, opaque_u16=opaque_u16)
        document = self.catalog.document('LevelInfo')
        matches = [s for s in document.findall('Story') if s.get('id') == str(story_id)]
        if len(matches) != 1:
            raise ValueError('unique_Story_required')
        story = matches[0]
        difficulty = story.findall('Difficulty')[difficulty_index]
        battle = difficulty.findall('Battle')
        if len(battle) != 1 or any(n.tag != 'Card' for n in battle[0]):
            raise ValueError('only_direct_fixed_primary_cards_supported')
        if len(battle[0]) != 2 or any(set(n.attrib) != {'id', 'level', 'star'} for n in battle[0]):
            raise ValueError('only_two_selected_unmodified_primary_descriptors')
        primary = [self.birth(xml_integer(n, 'id'), xml_integer(n, 'level'), xml_integer(n, 'star')) for n in battle[0]]
        memberships = [n for n in document.findall('BattleField')
                       if any(v.get('id') == str(story_id) for v in n.findall('BattleId'))]
        if len(memberships) != 1:
            raise ValueError('unique_BattleField_membership_required_for_gate_hypothesis')
        gate = xml_integer(memberships[0], 'AI')
        special_nodes = difficulty.findall('SpecialInfo')
        if len(special_nodes) > 1:
            raise ValueError('duplicate_SpecialInfo')
        extras, dialog = [], None
        if special_nodes:
            for n in special_nodes[0]:
                if n.tag == 'Dialog' and dialog is None:
                    dialog = xml_integer(n, 'id')
                elif n.tag == 'ExtraCard':
                    down = xml_integer(n, 'down')
                    if down not in (0, 1):
                        raise ValueError('unsupported_extra_side')
                    if any(n.get(key) not in (None, '0') for key in ('ins', 'rune', 'skin')):
                        raise ValueError('nonzero_extra_equipment_outside_pilot')
                    extras.append({'down': bool(down), 'id': xml_integer(n, 'id'),
                                   'level': xml_integer(n, 'level'), 'stars': xml_integer(n, 'star'),
                                   'inscription': 0, 'rune': 0, 'skin': 0,
                                   'pre_entry_birth': self.birth(xml_integer(n, 'id'), xml_integer(n, 'level'), xml_integer(n, 'star'))})
                else:
                    raise ValueError('unselected_SpecialInfo_branch')
        if dialog is None:
            raise ValueError('Dialog_prediction_not_selected_absent_default')
        return {
            'kind': 'Story3_4_source_rule_prediction', 'snapshot': self.snapshot,
            'manifest_sha256': SNAPSHOTS[self.snapshot]['manifest_sha256'],
            'selector': {'route': 0, 'StoryID': story_id, 'DifficultyOrdinal': difficulty_index,
                         'opaque_u16_external_condition': opaque_u16},
            'source_identity': binding, 'primary_NPC_cards': primary,
            'enemy_BP_predicted_mechanism_fields': {
                'level': xml_integer(difficulty, 'level'), 'icon': xml_integer(difficulty, 'icon'),
                'wall_HP': xml_integer(difficulty, 'HP'), 'strategy_round_gate': gate,
                'strategy': {'id': 0, 'level': 0, 'exp': 0, 'locked': 0}},
            'gate_hypothesis_source': {'BattleField_attributes': dict(memberships[0].attrib),
                                      'rule': 'unique StoryID BattleId membership -> parent AI',
                                      'status': 'source_informed_training_hypothesis_not_native_server_mapping'},
            'special_info': {'dialog_id': dialog, 'extra_cards': extras, 'victory_conditions': []},
            'initializer': {'tuple': [-1, -1, -1], 'stats_bool_both_sides': False,
                            'max_native_turns': 80,
                            'status': 'original successful ordinary callback/ctor source; no arbitrary XML HP-to-tuple'},
            'legacy_live_observer_semantic_aliases': {
                'BattleCard.blessing1': 'inscription: original Card+24 -> BattleCard+54',
                'BattleCard.blessing2': 'rune: original Card+28 -> BattleCard+58',
                'not_the_same_as': ['Card14.bless', 'Card14.lucky'],
                'original_public_observer_field_names_and_bytes_not_changed': True},
            'field_roles': {
                'XML_direct': ['primary ID/count/order/level/stars', 'BP level/icon/HP', 'Dialog/ordered ExtraCard sixfields'],
                'training_learned_hypotheses': ['absent NPC exp/bless/lucky/evolve/inscription/rune/skin/locked ->0',
                                              'absent strategy -> id/level/exp/locked0', 'AI -> gate mapping'],
                'native_client_source_candidates': ['config birth base/growth', 'ordered base star skills/priority',
                                                     'ordinary tuple -1/false', 'normal ctor max80'],
                'external_observed_not_predicted': ['player BP/Card14/strategy and commands', 'UID relations/zeros',
                                                     'actual RNG tape/position', 'opaqueBP+60 and identity fields',
                                                     'raw Card+3a', 'DateTime8short', 'unknown request opaque meaning'],
                'blocked_until_specific_native_or_live_evidence': ['extra field-entry/aura-affected phase0 state',
                                                                    'live complete effective skill vector/faction',
                                                                    'full scope default/server formula generalization']},
            'phase0_effective_state_prediction': None,
            'training_fit_is_not_prospective_acceptance': True, 'B_or_G_counts_increased': False}
