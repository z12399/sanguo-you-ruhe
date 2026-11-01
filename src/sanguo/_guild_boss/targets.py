"""Exact source-selected rotation scope. Pure constants; no files/native imports.

The position below is the original initial UP vector index, not BattleCard+10.
Guild1101 remains on its historical composer and is not a rotation alias.
"""
TARGETS = {
    ("GuildBossLevelInfo", 1100): ("guild_boss_start", "guild_boss_response", 8, 585),
    ("SpecialBossLevelInfo", 1000): ("boss_start", "special_boss_response", 7, 582),
    ("SpecialBossLevelInfo", 1001): ("boss_start", "special_boss_response", 7, 596),
    ("SpecialBossLevelInfo", 1002): ("boss_start", "special_boss_response", 7, 595),
    ("SpecialBossLevelInfo", 1003): ("boss_start", "special_boss_response", 7, 597),
    ("SpecialBossLevelInfo", 1004): ("boss_start", "special_boss_response", 7, 598),
    ("SpecialBossLevelInfo", 1005): ("boss_start", "special_boss_response", 7, 592),
    ("SpecialBossLevelInfo", 1010): ("boss_start", "special_boss_response", 7, 583),
    ("SpecialBossLevelInfo", 1011): ("boss_start", "special_boss_response", 7, 596),
    ("SpecialBossLevelInfo", 1012): ("boss_start", "special_boss_response", 7, 595),
    ("SpecialBossLevelInfo", 1013): ("boss_start", "special_boss_response", 7, 597),
    ("SpecialBossLevelInfo", 1014): ("boss_start", "special_boss_response", 7, 598),
    ("SpecialBossLevelInfo", 1015): ("boss_start", "special_boss_response", 7, 592),
}

PRIMARY_POSITIONS = {
    ("GuildBossLevelInfo", 1100): 0,
    ("SpecialBossLevelInfo", 1000): 0,
    ("SpecialBossLevelInfo", 1001): 0,
    ("SpecialBossLevelInfo", 1002): 0,
    ("SpecialBossLevelInfo", 1003): 1,
    ("SpecialBossLevelInfo", 1004): 0,
    ("SpecialBossLevelInfo", 1005): 0,
    ("SpecialBossLevelInfo", 1010): 0,
    ("SpecialBossLevelInfo", 1011): 0,
    ("SpecialBossLevelInfo", 1012): 0,
    ("SpecialBossLevelInfo", 1013): 1,
    ("SpecialBossLevelInfo", 1014): 0,
    ("SpecialBossLevelInfo", 1015): 0,
}
LEGACY_TARGETS = frozenset({("GuildBossLevelInfo", 1100), ("SpecialBossLevelInfo", 1015)})


def target_tuple(resource, config_id, error="supported_rotation_resource_config_pair"):
    if type(resource) is not str or type(config_id) is not int or (resource, config_id) not in TARGETS:
        raise ValueError(error)
    return TARGETS[(resource, config_id)]
