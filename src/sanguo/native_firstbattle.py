"""A fixed, sourced FirstBattle XML producer and explicitly conditional bootstrap.

This does not make legacy CardLevelInfo/server generation executable. The
original load return remains0; the source-backed UI caller ignores that value.
"""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import xml.etree.ElementTree as ET

from sanguo.native_battle import _guard_mutation
from sanguo.native_replay import NativeReplayBattle, NativeReplayError, REPLAY_CTOR
from sanguo.native_wire_replay import NativeWireReplayBattle

SOURCE_SHA256 = sha256(Path(__file__).read_bytes()).hexdigest()
MANIFESTS = {'dabf62aba1d18d846e2fd044f6201a155f238201ec3d21fca8132def3032b149',
             'ab00122a0cd62afd6d3d4a5c3010a95b12029d46fd210cbca15d063ab94abfaf'}
XML_SHA256 = 'aebe7269f3c7a11d365a7711a67da5cfdf98276a5ccf8c99f6741cf57df7d39b'


class NativeFirstBattle(NativeWireReplayBattle):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.provider.manifest_sha256 not in MANIFESTS:
            raise NativeReplayError('FirstBattle adapter requires one audited manifest')
        self.firstbattle_tokens = {}
        self.firstbattle_active = None
        self.firstbattle_readback = None
        self.firstbattle_ctor_modes = []
        self._observe_firstbattle_ctors = False

        def observe(machine, pc, size, context):
            if self._observe_firstbattle_ctors:
                self.firstbattle_ctor_modes.append(machine.reg_read(self.oracle.regs.UC_ARM64_REG_W3))
                if len(self.firstbattle_ctor_modes) > 2:
                    raise NativeReplayError('Unexpected additional source player constructor')
        p = self.oracle.BASE + 0xa087ac
        self.oracle.uc.hook_add(self.oracle.uc_api.UC_HOOK_CODE, observe, begin=p, end=p)

    @_guard_mutation
    def load_configured_firstbattle(self):
        if self.logic is not None or self.active_replay is not None or not self.combat_readiness or not self.combat_readiness.get('passed'):
            raise NativeReplayError('Load source in ready pre-battle VM')
        raw = self.provider.read('config/FirstBattle.xml', reason='audited_FirstBattle_source')
        if sha256(raw).hexdigest() != XML_SHA256:
            raise NativeReplayError('FirstBattle source differs from audited XML')
        xml = ET.fromstring(raw)
        if xml.tag != 'Replay' or xml.find('ListStr') is not None:
            raise NativeReplayError('Audited original FirstBattle shape differs')
        replay = self.oracle.allocate(0x150)
        self._call(REPLAY_CTOR, replay)
        original_return = self._call(0x9d0460, replay, self.oracle.cpp_string('config/FirstBattle.xml')) & 1
        if original_return != 0:
            raise NativeReplayError('Original false return changed; do not normalize to success')
        value, cards, special = self._native_view(replay)
        card_readbacks = {}
        for side, tag in [('down', 'Player1'), ('up', 'Player2')]:
            node = xml.find(tag)
            row = value['playerinfo' + side]
            if (row['name'], row['level'], row['hp'], row['icon'], row['strategy']['id'], row['strategy']['level']) != (
                    node.get('name'), int(node.get('level')), int(node.get('HP')), int(node.get('icon')),
                    int(node.get('StrategyID')), int(node.get('StrategyLevel'))):
                raise NativeReplayError('Original XML player parameters differ')
            nodes = list(node.findall('Card'))
            if len(cards[side]) != len(nodes):
                raise NativeReplayError('Original XML Card count differs')
            card_readbacks[side] = []
            for pointer, source, fields in zip(cards[side], nodes, row['card']):
                six = {k: int(source.get(key, '0')) for k, key in [('id', 'id'), ('level', 'level'),
                    ('stars', 'star'), ('inscription', 'inscription'), ('rune', 'rune'), ('skin', 'skin')]}
                if any(fields[k] != n for k, n in six.items()):
                    raise NativeReplayError('Actual six-field XML Card producer differs')
                actual = self.player_card_snapshot(pointer)
                if actual['fields'] != fields:
                    raise NativeReplayError('Full14 XML Card readback differs')
                self.cards.append(pointer)
                self.card_inputs[pointer] = {'card_id': fields['id'], 'level': fields['level'], 'stars': fields['stars'],
                    'blessing1': fields['inscription'], 'blessing2': fields['rune'], 'skin': fields['skin']}
                self.player_cards[pointer] = {'input': deepcopy(fields), 'native_card': actual,
                    'input_source': {'kind': 'original_packaged_XML', 'member': 'assets/config/FirstBattle.xml',
                        'sha256': XML_SHA256, 'not_account_or_server_payload': True},
                    'defaults_used_for_known_json_fields': [], 'source_sha256': SOURCE_SHA256}
                card_readbacks[side].append(actual)
        tape = [int(n.get('v')) for n in xml.find('RandInfo').findall('r')]
        if value['randinfo']['vectorrandom'] != tape or len(tape) != 256 or value['turnofstrategy'] != []:
            raise NativeReplayError('Original source tape/empty command list differs')
        if value['wire_fields']['source_random_position'] != 0 or special['dialog_id'] != 21000 or len(special['extra_cards']) != 7:
            raise NativeReplayError('Original source RNG/SpecialInfo differs')
        key = 'FirstBattle:' + str(len(self.firstbattle_tokens) + 1)
        snapshot = {'id': key, 'source': {'kind': 'original_packaged_XML', 'member': 'assets/config/FirstBattle.xml',
            'sha256': XML_SHA256, 'manifest_sha256': self.provider.manifest_sha256},
            'original_load_return': original_return, 'return_interpretation': 'original ListStr absent -> false; true Login caller ignores return',
            'random': {'position': 0, 'tape': tape}, 'special_info': special,
            'native_value': value, 'native_Card_readbacks': card_readbacks,
            'XML_to_native_Card_producer_verified_in_this_source': True,
            'legacy972_server_producer_verified': False, 'live_equivalence_verified': False}
        self.replays[key] = {'pointer': replay, 'cards': cards, 'payload': value, 'snapshot': snapshot}
        self.firstbattle_tokens[key] = deepcopy(snapshot)
        return deepcopy(snapshot)

    @_guard_mutation
    def initialize_configured_firstbattle(self, token, *, route, max_native_turns, command_policy):
        if token not in self.firstbattle_tokens or self.firstbattle_active is not None:
            raise NativeReplayError('Owned unused configured-source token required')
        if route != 'conditional_ordinary_false_stats' or type(max_native_turns) is not int or max_native_turns != 80:
            raise NativeReplayError('Only explicitly conditional false-stats/default80 bootstrap is audited')
        if command_policy != 'preserve_original_empty_list_native_default':
            raise NativeReplayError('Original empty commands cannot be silently replaced by Auto/manual claims')
        self.firstbattle_active = {'token': token, 'route': route, 'max_native_turns': max_native_turns,
            'command_policy': command_policy, 'actual_Login_to_UI_policy_verified': False}
        self._observe_firstbattle_ctors = True
        try:
            state = NativeReplayBattle.initialize_from_replay(self, token, route='battle_start', max_turns=max_native_turns,
                boss_initialization=None, input_source={'kind': 'synthetic',
                    'description': 'Original FirstBattle XML producer, conditional ordinary false-stats bootstrap; not live UI policy',
                    'source_XML_sha256': XML_SHA256, 'source_manifest_sha256': self.provider.manifest_sha256})
        finally:
            self._observe_firstbattle_ctors = False
        if self.firstbattle_ctor_modes != [0, 0] or not self.replay_start_readback['passed']:
            raise NativeReplayError('Two exact false-stats constructors/readbacks required')
        self.input_readback['field_sources']['Card'] = 'original FirstBattle XML -> BattleReplay.loadPlayerInfo -> original Card ctor/makeInfo; complete64B source vectors to initPlayers'
        self.firstbattle_readback = {'passed': True, 'source_original_return': 0,
            'complete_parent_readbacks': deepcopy(self.replay_start_readback),
            'native_ctor_bool_W3': deepcopy(self.firstbattle_ctor_modes),
            'conditional_policy': deepcopy(self.firstbattle_active), 'initial_state': deepcopy(state),
            'Dialog_UI_executed': False, 'native_battle_end_claimed': False}
        return deepcopy(self.firstbattle_readback)

    def receipt(self):
        result = super().receipt()
        result['executor_sources']['draft_native_firstbattle_sha256'] = SOURCE_SHA256
        result['configured_FirstBattle_XML'] = {'sources': deepcopy(self.firstbattle_tokens),
            'active': deepcopy(self.firstbattle_active), 'before_start': deepcopy(self.firstbattle_readback),
            'scope': 'original XML Card producer plus explicitly conditional core initialization',
            'limits': ['original false load return retained, never changed into native true',
                'not CardLevelInfo/getCard; no legacy972 coverage promotion',
                'Login/UI selector, Dialog behavior and player commands beyond empty source are not runtime-verified',
                'not server packet, held-out match or legal player-development evidence']}
        if self.firstbattle_active is not None:
            parent = result['native_initial_replay']
            parent['frozen_parent_API_limits'] = parent['limits']
            parent['limits'] = list(result['configured_FirstBattle_XML']['limits'])
        return result
