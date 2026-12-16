"""Profile loading, validation and prompt generation (framescout_core.profiles.load_profiles)."""
import json

import numpy as np
import pytest

from framescout_core.profiles import kept_words, load_profiles, query_labels
from framescout_core.quick import like_profile, quick_profile
from framescout_scoring import text_queries

GENERIC = ['A photograph of {t}.', 'An image showing {t}.', 'A detailed photo of {t}.',
           'A scene featuring {t}.']


def generic(target):
    return [template.format(t=target) for template in GENERIC]


def write_profiles(folder, data, encoding='utf-8'):
    path = folder / 'profiles.json'
    path.write_text(json.dumps(data, ensure_ascii=False), encoding=encoding)
    return path


def test_name_only_profile_gets_four_generic_prompts(tmp_path):
    path = write_profiles(tmp_path, {'profiles': [{'name': 'Golden Retriever'}]})
    [profile] = load_profiles(path)
    assert profile == {'name': 'Golden Retriever', 'prompts': generic('Golden Retriever'), 'generated': 4,
                       'refs': []}


def test_context_features_and_custom_prompts_are_combined_in_order(tmp_path):
    path = write_profiles(tmp_path, {'profiles': [{
        'name': 'Red car', 'context': 'Vehicles', 'features': ' red bodywork, four wheels ',
        'prompts': ['a red sports car'], 'reference_images': []}]})
    [profile] = load_profiles(path)
    assert profile['prompts'] == generic('Red car (Vehicles)') + [
        'A photograph of Red car (Vehicles), with red bodywork, four wheels.',
        'An image showing red bodywork, four wheels, depicting Red car (Vehicles).',
        'a red sports car']
    # the six generated prompts form the template ensemble, the custom one stays apart
    assert profile['generated'] == 6


def test_query_labels_name_the_queries_in_scoring_order(tmp_path):
    # the averaged generated texts first, named by the motif, then each custom text
    path = write_profiles(tmp_path, {'profiles': [{
        'name': 'Red car', 'context': 'Vehicles', 'features': 'four wheels',
        'prompts': ['a red sports car', 'a car in the snow']}]})
    [profile] = load_profiles(path)
    assert query_labels(profile) == ['motif "Red car"', '"a red sports car"', '"a car in the snow"']
    assert query_labels(quick_profile('a dog')) == ['motif "a dog"']
    # "Find similar" has no text
    assert query_labels(like_profile('/photos/a.jpg', 'Full image')) == []


def test_query_labels_follow_the_queries_of_the_scoring(tmp_path):
    # Match.query indexes framescout_scoring.text_queries and the cards name it by
    # query_labels, two modules kept in step only by this test. A one-hot vector per prompt
    # shows which prompts each query is made of.
    path = write_profiles(tmp_path, {'profiles': [
        {'name': 'Red car', 'features': 'four wheels', 'prompts': ['a red sports car', 'a car in the snow']},
        {'name': 'Dog'}]})
    for profile in [*load_profiles(path), quick_profile('a dog'), like_profile('/photos/a.jpg', 'Full image')]:
        prompts, generated = profile['prompts'], profile['generated']
        queries = text_queries(np.eye(len(prompts), max(len(prompts), 1)), generated)
        labels = query_labels(profile)
        assert len(labels) == len(queries)
        made_of = [np.flatnonzero(q).tolist() for q in queries]
        if generated:
            # the motif first: the average of the generated prompts
            assert labels[0] == f'motif "{profile["name"]}"' and made_of[0] == list(range(generated))
        for label, parts in list(zip(labels, made_of))[1 if generated else 0:]:
            assert len(parts) == 1 and label == f'"{prompts[parts[0]]}"'


def test_query_labels_show_custom_texts_without_stray_white_space(tmp_path):
    # a custom text is used as written, but its name on a card has no line break
    # or padding inside the quotes
    path = write_profiles(tmp_path, {'profiles': [{
        'name': 'Red car', 'prompts': ['  a red\n sports   car \n', 'a car in the snow']}]})
    [profile] = load_profiles(path)
    assert profile['prompts'][-2] == '  a red\n sports   car \n'
    assert query_labels(profile) == ['motif "Red car"', '"a red sports car"', '"a car in the snow"']


def test_name_is_stripped(tmp_path):
    path = write_profiles(tmp_path, {'profiles': [{'name': '  Red car  ', 'context': '  '}]})
    [profile] = load_profiles(path)
    assert profile['name'] == 'Red car'
    assert profile['prompts'] == generic('Red car')


def test_reference_paths_are_resolved_relative_to_the_profile_file(tmp_path):
    folder = tmp_path / 'project'
    folder.mkdir()
    path = write_profiles(folder, {'profiles': [{'name': 'Dog', 'reference_images': ['references/dog/a.jpg']}]})
    [profile] = load_profiles(path)
    assert profile['refs'] == [(folder / 'references' / 'dog' / 'a.jpg').resolve()]


def test_utf8_bom_and_non_ascii_names_are_accepted(tmp_path):
    path = write_profiles(tmp_path, {'profiles': [{'name': 'Bär'}]}, encoding='utf-8-sig')
    assert path.read_bytes().startswith(b'\xef\xbb\xbf')
    assert [p['name'] for p in load_profiles(path)] == ['Bär']


def test_legacy_v3_mapping_of_names_to_prompts(tmp_path):
    path = write_profiles(tmp_path, {'Dog': ['a dog on a meadow'], 'Cat': []})
    profiles = load_profiles(path)
    assert [p['name'] for p in profiles] == ['Dog', 'Cat']
    assert profiles[0]['prompts'] == generic('Dog') + ['a dog on a meadow']
    assert profiles[1]['prompts'] == generic('Cat')
    assert [p['generated'] for p in profiles] == [4, 4]


@pytest.mark.parametrize('data', [
    [{'name': 'Dog'}],                 # top-level list
    {'profiles': {'name': 'Dog'}},     # "profiles" is not a list
    {'profiles': ['Dog']},             # a profile is not an object
    {'profiles': []},                  # nothing to search for
])
def test_invalid_document_structure_is_rejected(tmp_path, data):
    with pytest.raises(ValueError):
        load_profiles(write_profiles(tmp_path, data))


def test_malformed_json_raises_a_value_error(tmp_path):
    path = tmp_path / 'profiles.json'
    path.write_text('{"profiles": [', encoding='utf-8')
    with pytest.raises(ValueError):  # json.JSONDecodeError is a ValueError
        load_profiles(path)


@pytest.mark.parametrize('profile', [{}, {'name': ''}, {'name': '   '}, {'name': 7}])
def test_missing_or_blank_name_is_rejected(tmp_path, profile):
    with pytest.raises(ValueError):
        load_profiles(write_profiles(tmp_path, {'profiles': [profile]}))


@pytest.mark.parametrize('second', ['RED CAR', ' Red car', 'red car  '])
def test_duplicate_names_are_rejected_case_and_whitespace_insensitively(tmp_path, second):
    # names are stored stripped; " Red car" would otherwise merge with "Red car"
    path = write_profiles(tmp_path, {'profiles': [{'name': 'Red car'}, {'name': second}]})
    with pytest.raises(ValueError):
        load_profiles(path)


@pytest.mark.parametrize('field, value', [
    ('context', 1), ('features', ['red']), ('prompts', 'a red car'),
    ('reference_images', 'a.jpg'), ('prompts', ['ok', '  ']), ('prompts', [3]),
    ('reference_images', ['']),
])
def test_wrong_field_types_or_blank_entries_are_rejected(tmp_path, field, value):
    path = write_profiles(tmp_path, {'profiles': [{'name': 'Red car', field: value}]})
    with pytest.raises(ValueError):
        load_profiles(path)


def test_a_file_without_profiles_is_rejected(tmp_path):
    with pytest.raises(ValueError):
        load_profiles(write_profiles(tmp_path, {'profiles': []}))


def word_count(text):
    """A stand-in tokenizer: one token per word plus a start and an end token."""
    return len(text.split()) + 2


def test_kept_words_is_none_for_a_text_the_model_reads_whole():
    assert kept_words('a red car', word_count, 5) is None


def test_kept_words_are_the_longest_start_that_fits():
    assert kept_words('a red car  in   the rain', word_count, 5) == 'a red car'


def test_a_word_cut_in_its_middle_is_not_kept():
    # "spoiler" takes two tokens, and only one of them fits
    def count(text):
        return sum(2 if word == 'spoiler' else 1 for word in text.split()) + 2

    assert kept_words('a red spoiler', count, 5) == 'a red'
