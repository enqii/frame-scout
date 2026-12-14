"""The one-time conversion of the user's files from the names of earlier versions (framescout_core.migration)."""
import json
import sqlite3
from pathlib import Path

import pytest

from framescout_core.migration import migrate_results, migrate_user_files
from framescout_core.signature import DEFAULT_YOLO_MODEL, prepare_cache


def write(path, data):
    path.write_text(json.dumps(data), encoding='utf-8')
    return path


def stored(path):
    return json.loads(path.read_text(encoding='utf-8'))


def test_the_context_of_a_profile_gets_its_new_name_and_the_file_a_backup(tmp_path):
    profiles = write(tmp_path / 'profiles.json', {'note': 'kept', 'profiles': [
        {'name': 'Red car', 'franchise': 'Vehicles', 'features': 'red paint'},
        {'name': 'Dog', 'features': 'brown fur'}]})
    before = profiles.read_bytes()
    log = []
    migrate_user_files(profiles, tmp_path / 'settings.json', log.append)
    data = stored(profiles)
    assert data == {'note': 'kept', 'profiles': [{'name': 'Red car', 'context': 'Vehicles', 'features': 'red paint'},
                                                 {'name': 'Dog', 'features': 'brown fur'}]}
    # the field keeps its place in the profile
    assert list(data['profiles'][0]) == ['name', 'context', 'features']
    assert (tmp_path / 'profiles.json.bak').read_bytes() == before
    assert len(log) == 1


def test_a_profile_with_both_names_filled_is_left_as_it_is(tmp_path):
    entry = {'name': 'Red car', 'franchise': 'Vehicles', 'context': 'Cars'}
    profiles = write(tmp_path / 'profiles.json', {'profiles': [entry]})
    before = profiles.read_bytes()
    migrate_user_files(profiles, tmp_path / 'settings.json', print)
    assert profiles.read_bytes() == before and not (tmp_path / 'profiles.json.bak').exists()


@pytest.mark.parametrize('context', ['', '  '])
def test_an_empty_context_next_to_the_old_field_gets_its_value(tmp_path, context):
    # the app's edit form writes an empty context next to the old field of a profile it read
    # before the conversion, e.g. from a restored profiles.json.bak
    profiles = write(tmp_path / 'profiles.json', {'profiles': [
        {'name': 'Red car', 'franchise': 'Vehicles', 'context': context, 'features': 'red paint'}]})
    migrate_user_files(profiles, tmp_path / 'settings.json', print)
    assert stored(profiles) == {'profiles': [{'name': 'Red car', 'context': 'Vehicles', 'features': 'red paint'}]}


def test_a_transient_read_error_does_not_skip_the_conversion(tmp_path, monkeypatch):
    # on Windows another program may hold the file for a moment at the app's start
    profiles = write(tmp_path / 'profiles.json', {'profiles': [{'name': 'Red car', 'franchise': 'Vehicles'}]})
    real_read = Path.read_bytes
    calls = []

    def flaky(self):
        calls.append(self)
        if len(calls) == 1:
            raise PermissionError('in use')
        return real_read(self)

    monkeypatch.setattr(Path, 'read_bytes', flaky)
    migrate_user_files(profiles, tmp_path / 'settings.json', print, retry_delay=0)
    assert stored(profiles) == {'profiles': [{'name': 'Red car', 'context': 'Vehicles'}]}


@pytest.mark.parametrize('old, expected', [
    ({'photo_folder': 'D:\\Photos'}, {'photo_folders': ['D:\\Photos']}),
    ({'photo_folder': '  '}, {'photo_folders': []}),
    # a saved folder list wins; a value that is no folder is dropped (the backup keeps it)
    ({'photo_folder': 'D:\\Old', 'photo_folders': ['E:\\New']}, {'photo_folders': ['E:\\New']}),
    ({'photo_folder': 5}, {}),
])
def test_the_single_photo_folder_becomes_a_folder_list_and_the_file_a_backup(tmp_path, old, expected):
    settings = write(tmp_path / 'settings.json', {**old, 'top': 300})
    before = settings.read_bytes()
    migrate_user_files(tmp_path / 'profiles.json', settings, print)
    assert stored(settings) == {**expected, 'top': 300}
    assert (tmp_path / 'settings.json.bak').read_bytes() == before


def test_current_missing_and_unreadable_files_are_left_as_they_are(tmp_path):
    profiles = write(tmp_path / 'profiles.json', {'profiles': [{'name': 'Dog', 'context': 'Pets'}]})
    settings = tmp_path / 'settings.json'
    settings.write_bytes(b'{"photo_folder": ')  # unreadable: the app reports it and never replaces it
    before = profiles.read_bytes(), settings.read_bytes()
    log = []
    migrate_user_files(profiles, settings, log.append)
    assert (profiles.read_bytes(), settings.read_bytes()) == before
    assert not list(tmp_path.glob('*.bak')) and log == []
    migrate_user_files(tmp_path / 'missing.json', tmp_path / 'missing-settings.json', log.append)
    assert not (tmp_path / 'missing.json').exists() and not (tmp_path / 'missing-settings.json').exists()


def cache_with(tmp_path, rows):
    con = sqlite3.connect(tmp_path / 'cache.sqlite3')
    prepare_cache(con, True, 12, .3, DEFAULT_YOLO_MODEL)
    for path, labels in rows:
        con.execute('INSERT INTO features VALUES (?,?,?,?,?,?)', (path, 'sig', 1, 2, json.dumps(labels), b'v'))
    con.commit()
    return con


def labels_of(con):
    return dict((path, json.loads(labels)) for path, labels in con.execute('SELECT path, labels FROM features'))


def test_the_german_crop_label_of_the_cache_becomes_the_english_one_once(tmp_path):
    con = cache_with(tmp_path, [('a.jpg', ['Gesamtbild', 'Person 1']), ('b.jpg', ['Full image']),
                                ('c.jpg', ['Gesamtbild'])])
    migrate_results(con, tmp_path, print)
    assert labels_of(con) == {'a.jpg': ['Full image', 'Person 1'], 'b.jpg': ['Full image'], 'c.jpg': ['Full image']}
    # converted once: a later row is not looked at again
    con.execute('INSERT INTO features VALUES (?,?,?,?,?,?)', ('d.jpg', 'sig', 1, 2, '["Gesamtbild"]', b'v'))
    con.commit()
    migrate_results(con, tmp_path, print)
    assert labels_of(con)['d.jpg'] == ['Gesamtbild']
    con.close()


class DamagedCache:
    """A cache connection whose update of the crop labels hits a damaged page."""

    def __init__(self, con):
        self.con = con

    def execute(self, sql, *args):
        if sql.startswith('UPDATE'):
            raise sqlite3.DatabaseError('database disk image is malformed')
        return self.con.execute(sql, *args)

    def __getattr__(self, name):
        return getattr(self.con, name)


def test_a_cache_whose_labels_cannot_be_converted_is_logged_and_tried_again(tmp_path):
    # the search leaves out only the photos whose rows cannot be read; the conversion must not fail it
    con = cache_with(tmp_path, [('a.jpg', ['Gesamtbild'])])
    log = []
    migrate_results(DamagedCache(con), tmp_path, log.append)
    assert len(log) == 1 and con.execute('PRAGMA user_version').fetchone()[0] == 0
    migrate_results(con, tmp_path, print)
    assert labels_of(con) == {'a.jpg': ['Full image']}
    con.close()


def test_the_old_thumbnail_folder_is_moved_into_the_thumbnails(tmp_path):
    con = cache_with(tmp_path, [])
    old, thumbs = tmp_path / 'vorschaubilder', tmp_path / 'thumbnails'
    old.mkdir()
    thumbs.mkdir()
    (old / 'a.jpg').write_bytes(b'old a')
    (old / 'b.jpg').write_bytes(b'old b')
    (thumbs / 'b.jpg').write_bytes(b'current b')
    log = []
    migrate_results(con, tmp_path, log.append)
    assert not old.exists()
    assert (thumbs / 'a.jpg').read_bytes() == b'old a' and (thumbs / 'b.jpg').read_bytes() == b'current b'
    assert len(log) == 1
    con.close()


def test_an_old_thumbnail_folder_with_a_subfolder_stays(tmp_path):
    con = cache_with(tmp_path, [])
    old = tmp_path / 'vorschaubilder'
    (old / 'kept').mkdir(parents=True)
    (old / 'a.jpg').write_bytes(b'old a')
    log = []
    migrate_results(con, tmp_path, log.append)
    assert (old / 'kept').is_dir() and (tmp_path / 'thumbnails' / 'a.jpg').read_bytes() == b'old a'
    assert any('vorschaubilder' in line for line in log)
    con.close()
