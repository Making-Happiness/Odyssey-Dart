"""Driving rules tested without downloading data or contacting any service."""
import socket
import sys
import unittest
from unittest.mock import patch
from car_access import allowed_way, directions, speed, usable_node
from car_turns import restrictions, compile_turns
import build_driving_pilot


class DrivingRules(unittest.TestCase):
    def test_access_and_direction(self):
        self.assertFalse(allowed_way({'highway': 'footway'}))
        self.assertFalse(allowed_way({'highway': 'residential', 'motorcar': 'no'}))
        self.assertTrue(allowed_way({'highway': 'residential', 'access': 'private', 'motorcar': 'yes'}))
        self.assertFalse(allowed_way({'highway': 'service', 'access': 'destination'}))
        self.assertFalse(allowed_way({'highway': 'residential', 'motorcar:conditional': 'yes @ (Mo-Fr)'}))
        self.assertFalse(usable_node({'tags': {'barrier': 'bollard'}}))
        self.assertFalse(allowed_way({'highway': 'residential', 'motorcar:forward:conditional': 'no @ (Mo-Fr)'}))
        self.assertEqual(directions({'highway': 'residential', 'oneway': '-1'}), (-1,))
        self.assertEqual(directions({'highway': 'residential', 'junction': 'roundabout'}), (1,))
        self.assertEqual(directions({'highway': 'residential', 'oneway': 'reversible'}), ())

    def test_estimated_speeds_respect_numeric_limits(self):
        self.assertEqual(speed({'highway': 'residential', 'maxspeed': '10'}, 1), 10)
        self.assertAlmostEqual(speed({'highway': 'primary', 'maxspeed': '10 mph'}, 1), 16.09344)
        self.assertEqual(speed({'highway': 'residential', 'maxspeed:backward': '5'}, -1), 5)
        self.assertEqual(speed({'highway': 'primary', 'maxspeed': '0'}, 1), 0)

    def relation(self, kind, via_type='node', extra=None):
        return dict(type='relation', tags={'type': 'restriction', 'restriction': kind, **(extra or {})},
                    members=[dict(type='way', ref=10, role='from'),
                             dict(type=via_type, ref=1, role='via'),
                             dict(type='way', ref=20, role='to')])

    def test_only_turn_and_exceptions(self):
        edges = [[0, 1, 10, 1, 'A', 10], [1, 2, 10, 1, 'B', 20], [1, 3, 10, 1, 'C', 30]]
        rules, excluded = restrictions([self.relation('only_right_turn')])
        self.assertFalse(excluded)
        self.assertEqual(compile_turns(rules, {1: 1}, edges), [[0, 2]])
        self.assertEqual(restrictions([self.relation('no_left_turn', extra={'except': 'motorcar'})]), ([], set()))

    def test_unsupported_and_conditional_restrictions_close_ways(self):
        for r in (self.relation('no_left_turn', 'way'), self.relation('unknown'),
                  self.relation('no_left_turn', extra={'restriction:conditional': 'no_left_turn @ (Mo-Fr)'})):
            _, excluded = restrictions([r])
            self.assertTrue({10, 20}.issubset(excluded))

    def test_missing_input_never_downloads(self):
        with patch.object(socket, 'socket', side_effect=AssertionError('Network forbidden')):
            with patch.object(sys, 'argv', ['build_driving_pilot.py', '--source', '.data/no-driving-source.osm']):
                with self.assertRaises(FileNotFoundError):
                    build_driving_pilot.main()


if __name__ == '__main__':
    unittest.main()
