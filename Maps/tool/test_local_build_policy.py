"""Regression checks: map builders fail closed with no source/network fallback."""
import socket
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
import build_walking_pilot as walking
from place_source import read_country
from walking_source import read_local_extract


class LocalBuildPolicy(unittest.TestCase):
    def test_missing_source_never_uses_network(self):
        with patch.object(socket, 'socket', side_effect=AssertionError('Network forbidden')):
            with patch.object(sys, 'argv', ['build_walking_pilot.py','--source','.data/missing-policy-input.osm']):
                with self.assertRaises(FileNotFoundError):
                    walking.main()
            with self.assertRaises(FileNotFoundError):
                read_country(Path('.data/no-such-policy-folder'), 'PH')

    def test_local_osm_parses_without_network(self):
        path=Path(__file__).resolve().parents[1]/'.data/intramuros_walk_source.osm'
        if not path.exists():
            self.skipTest('Local source snapshot is not installed')
        with patch.object(socket, 'socket', side_effect=AssertionError('Network forbidden')):
            self.assertIn(b'"elements"', read_local_extract(path))

    def test_access_rules_are_conservative(self):
        self.assertTrue(walking.allowed({'highway':'footway'}))
        self.assertFalse(walking.allowed({'highway':'footway','foot':'no'}))
        self.assertFalse(walking.allowed({'highway':'residential','access':'private'}))
        self.assertFalse(walking.allowed({'highway':'pedestrian','area':'yes'}))
        self.assertFalse(walking.allowed({'highway':'motorway'}))
        self.assertFalse(walking.allowed({'highway':'footway','foot:conditional':'yes @ (10:00-12:00)'}))


if __name__=='__main__':
    unittest.main()
