#!/usr/bin/env python3
#  -*- coding: utf-8 -*-
from __future__ import annotations

__author__ = "Ivo Woltring"
__copyright__ = "Copyright (c) 2021 Ivo Woltring"
__license__ = "Apache 2.0"

import sys
import unittest
from pathlib import Path
from typing import Iterator, NamedTuple

from ivonet.files import read_rows
from ivonet.iter import ints
from ivonet.search import dijkstra

RECHARGE_COST = 229
POISON_COST = 173
SHIELD_COST = 113
DRAIN_DAMAGE = 2
DRAIN_HEALING = 2
DRAIN_COST = 73
MAGIC_MISSILE_DAMAGE = 4
MAGIC_MISSILE_COST = 53

sys.dont_write_bytecode = True

DEBUG = False


# noinspection DuplicatedCode
def _(*args, end="\n"):
    if DEBUG:
        print(" ".join(str(x) for x in args), end=end)


class Player(NamedTuple):
    mana: int = 500
    hp: int = 50
    shield_timer: int = 0
    poison_timer: int = 0
    recharge_timer: int = 0
    armor: int = 0


class Enemy(NamedTuple):
    """NOTE! put here your own input"""
    damage: int = 9
    hp: int = 58


class Move(NamedTuple):
    """The state of the fight at the start of a player turn."""
    player: Player
    enemy: Enemy


def apply_effects(me: Player, boss: Enemy) -> tuple[Player, Enemy]:
    """Applies the active effects at the start of a turn."""
    if me.shield_timer > 0:
        me = me._replace(shield_timer=me.shield_timer - 1, armor=7)
    if me.poison_timer > 0:
        me = me._replace(poison_timer=me.poison_timer - 1)
        boss = boss._replace(hp=boss.hp - 3)
    if me.recharge_timer > 0:
        me = me._replace(recharge_timer=me.recharge_timer - 1, mana=me.mana + 101)
    return me, boss


def cast_spells(player: Player, enemy: Enemy) -> Iterator[tuple[int, Player, Enemy]]:
    """Every spell the player can cast as (mana cost, player, enemy) right after casting it."""
    if player.mana >= MAGIC_MISSILE_COST:
        yield (MAGIC_MISSILE_COST,
               player._replace(mana=player.mana - MAGIC_MISSILE_COST, armor=0),
               enemy._replace(hp=enemy.hp - MAGIC_MISSILE_DAMAGE))
    if player.mana >= DRAIN_COST:
        yield (DRAIN_COST,
               player._replace(mana=player.mana - DRAIN_COST, hp=player.hp + DRAIN_HEALING, armor=0),
               enemy._replace(hp=enemy.hp - DRAIN_DAMAGE))
    if player.mana >= SHIELD_COST and player.shield_timer == 0:
        yield SHIELD_COST, player._replace(mana=player.mana - SHIELD_COST, shield_timer=6, armor=0), enemy
    if player.mana >= POISON_COST and player.poison_timer == 0:
        yield POISON_COST, player._replace(mana=player.mana - POISON_COST, poison_timer=6, armor=0), enemy
    if player.mana >= RECHARGE_COST and player.recharge_timer == 0:
        yield RECHARGE_COST, player._replace(mana=player.mana - RECHARGE_COST, recharge_timer=5, armor=0), enemy


def play(hard_mode=False):
    """The least amount of mana to win the fight (Dijkstra where the cost of a move is the mana of the spell)."""

    def successors(move: Move) -> Iterator[tuple[Move, int]]:
        player, enemy = move
        if hard_mode:
            player = player._replace(hp=player.hp - 1)
            if player.hp <= 0:
                return
        player, enemy = apply_effects(player, enemy)
        if enemy.hp <= 0:
            yield Move(player, enemy), 0  # the effects killed the boss, no spell needed
            return
        for mana_cost, new_player, new_enemy in cast_spells(player, enemy):
            new_player, new_enemy = apply_effects(new_player, new_enemy)
            if new_enemy.hp > 0:
                # reverse play (boss against me)
                new_player = new_player._replace(hp=new_player.hp - max(enemy.damage - player.armor, 1))
                if new_player.hp <= 0:
                    continue
            yield Move(new_player, new_enemy), mana_cost

    return dijkstra(Move(Player(), Enemy()), lambda move: move.enemy.hp <= 0, successors).cost


def part_1(source):
    return play()


def part_2(source):
    return play(hard_mode=True)


class UnitTests(unittest.TestCase):

    def setUp(self) -> None:
        print()
        day = str(ints(Path(__file__).name)[0])
        self.source = read_rows(str(Path(__file__).parent.joinpath(f"day_{day.zfill(2)}.input")))

    def test_part_1(self):
        self.assertEqual(1269, part_1(self.source))

    def test_part_2(self):
        self.assertEqual(1309, part_2(self.source))


if __name__ == '__main__':
    unittest.main()
