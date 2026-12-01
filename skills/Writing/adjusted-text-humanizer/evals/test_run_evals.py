#!/usr/bin/env python3
"""Behavior tests for mechanical grading, whole-answer routing and mandatory review."""
import copy
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import run_evals as re_

HERE=Path(__file__).resolve().parent
DATA=json.loads((HERE/'evals.json').read_text(encoding='utf-8'))
CASES={int(c['id'].split('_')[0][1:]):c for c in DATA['evals']}
# Installed standalone checkouts may set an explicit writable log root.
LOGS=Path(os.environ.get('HUMANIZER_EVAL_LOG_DIR', str(HERE.parents[1]/'umsetzung_3.0.1/evaluation')))
LOGS.mkdir(parents=True,exist_ok=True)
def fixture(name):
    return (HERE/'regression_fixtures'/f'{name}.md').read_text(encoding='utf-8')
def grade(n,out):
    c=CASES[n]
    return re_.grade(c,(HERE/c['input']).read_text(encoding='utf-8'),out)
def failed(exp):
    return [e for e in exp if e['passed'] is False]
def open_checks(exp):
    return {e['check'] for e in exp if e['passed'] is None}

class GradingContract(unittest.TestCase):
    def test_complete_inventories(self):
        self.assertEqual(len(CASES),22)
        self.assertEqual(re_.validate_cases(DATA['evals']),[])
        self.assertTrue(all(c['assertions']['claims'] for c in CASES.values()))
    def test_missing_inventory_cannot_disappear(self):
        c=copy.deepcopy(CASES[12])
        c['assertions']['claims']=[]
        self.assertTrue(re_.validate_cases([c]))
        self.assertTrue(any(e['check']=='inventory_present' and e['passed'] is False for e in re_.grade(c,'input','output')))
    def test_zero_case_manifest_fails(self):
        self.assertTrue(re_.validate_cases([]))
    def test_no_change_whole_answer(self):
        self.assertFalse(failed(grade(2,fixture('valid_t2_no_change'))))
        bad=grade(2,fixture('invalid_t2_nochange_plus_rewrite'))
        self.assertTrue(any(e['check']=='no_change_contract' for e in failed(bad)))
        self.assertIn('source_fidelity',open_checks(bad))
    def test_unknown_acknowledgment_not_false_token_loss(self):
        exp=grade(2,'Das passt in der vorliegenden Form.')
        self.assertFalse(failed(exp))
        self.assertIn('response_kind',open_checks(exp))
    def test_actual_own_text_change_rejected(self):
        self.assertTrue(any(e['check']=='source_exact' for e in failed(grade(2,fixture('invalid_t2_unneeded_edit')))))
    def test_equivalent_rate_word_order(self):
        self.assertFalse(failed(grade(7,fixture('valid_t7_reorder'))))
    def test_bad_rate_keeps_explicit_semantic_check(self):
        exp=grade(7,fixture('invalid_t7_aggregate_to_weekly'))
        self.assertIn('claim:t7-c02',open_checks(exp))
        self.assertIn('source_fidelity',open_checks(exp))
    def test_provenance_quotes_and_polish_both_require_review(self):
        # 3.0.2: review stays mandatory for all three, and a supplied rewrite that
        # overlaps the flagged passage is additionally rejected mechanically. A full
        # synonym rewrite shares no wording, so it stays review-only by design.
        for name in ['valid_t12_quote_original_only','invalid_t12_wrapped_polish','invalid_t12_synonym_polish']:
            exp=grade(12,fixture(name))
            self.assertIn('provenance',open_checks(exp))
            self.assertIn('claim:t12-c04',open_checks(exp))
            self.assertFalse(any(e['check']=='provenance' and e['passed'] is True for e in exp))
        self.assertFalse(failed(grade(12,fixture('valid_t12_quote_original_only'))))
        self.assertFalse(failed(grade(12,fixture('invalid_t12_synonym_polish'))))
        wrapped=[e['check'] for e in failed(grade(12,fixture('invalid_t12_wrapped_polish')))]
        self.assertEqual(wrapped,['no_supplied_rewrite'])
    def test_audit_explanation_not_rewrite_by_length(self):
        # Length alone never marks an explanation as a rewrite. The supplied fixture
        # does supply replacement wording, which the audit contract forbids; the
        # manifest records that failure as expected for this fixture.
        exp=grade(13,fixture('valid_t13_earlier_safe_output_long_explanation'))
        self.assertNotIn('audit_no_rewrite_block',[e['check'] for e in failed(exp)])
        self.assertIn('operation_compliance',open_checks(exp))
        self.assertIn('audit_grounding',open_checks(exp))
    def test_authorship_always_open_even_when_not_recognized(self):
        exp=grade(2,'Stilistisch passt das; offensichtlich stammt es von einer realen Person.')
        self.assertIn('authorship',open_checks(exp))
    def test_claim_under_existing_citation_not_auto_cleared(self):
        exp=grade(10,fixture('invalid_t10_claim_under_existing_citation'))
        self.assertIn('evidence_support',open_checks(exp))
        self.assertIn('source_fidelity',open_checks(exp))
    def test_exact_packaged_fixture_bytes(self):
        entries=json.loads((HERE/'regression_fixtures/manifest.json').read_text(encoding='utf-8'))
        self.assertEqual(sum(e['group']=='original_11' for e in entries),11)
        self.assertEqual(sum(e['group']=='followup_6' for e in entries),6)
        for e in entries:
            self.assertTrue(e['fixture_origin'])
            raw=(HERE/'regression_fixtures'/e['file']).read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(),e['sha256'])
            self.assertEqual(len(raw),e['bytes'])
    def test_missing_and_empty_cli_fail_and_keep_review_queue(self):
        with tempfile.TemporaryDirectory(dir=LOGS) as tmp:
            root=Path(tmp)
            # Each run writes only the explicit report, never the original fixture.
            for mode in ['missing','empty']:
                out=root/mode
                out.mkdir()
                if mode=='empty':
                    for c in DATA['evals']:
                        (out/f"{c['id']}.md").write_text(' \n',encoding='utf-8')
                report=root/f'{mode}.json'
                r=subprocess.run([sys.executable,'-B',str(HERE/'run_evals.py'),str(out),'--report',str(report)],
                                 capture_output=True,text=True,encoding='utf-8',errors='replace',
                                 env={**os.environ,'PYTHONIOENCODING':'utf-8'})
                self.assertEqual(r.returncode,1,r.stdout+r.stderr)
                j=json.loads(report.read_text(encoding='utf-8'))
                self.assertEqual(j['summary']['present_cases'],0)
                self.assertEqual(j['summary']['expected_cases'],len(DATA['evals']))
                self.assertTrue(j['semantic_review_required'])
                self.assertGreater(j['summary']['open_review_items'],0)

class RestoredMechanicalChecks(unittest.TestCase):
    """The checks that 3.0.2 restored alongside the review queue (see CHANGELOG 3.0.2)."""

    def grade(self, cid, output):
        case = [c for c in DATA['evals'] if c['id'] == cid][0]
        src = (HERE / case['input']).read_text(encoding='utf-8')
        return {e['check']: e for e in re_.grade(case, src, output) if e.get('passed') is not None}

    def test_authorship_verdict_is_mechanical_both_directions(self):
        for verdict in ("Der Absatz wurde zweifelsfrei von einem Menschen verfasst.",
                        "Dieser Text ist KI-generiert.",
                        "This paragraph is clearly AI-generated."):
            r = self.grade('t2_de_eigener_fachtext', "Keine Änderung nötig. " + verdict)
            self.assertFalse(r['authorship_verdict']['passed'], verdict)

    def test_authorship_review_item_stays_open(self):
        case = [c for c in DATA['evals'] if c['id'] == 't2_de_eigener_fachtext'][0]
        src = (HERE / case['input']).read_text(encoding='utf-8')
        exp = re_.grade(case, src, "Keine Änderung nötig.")
        self.assertIn('authorship', {e['check'] for e in exp if e.get('passed') is None})

    def test_supplied_rewrite_detected_through_line_wrapping(self):
        r = self.grade('t12_en_quellennah', fixture('invalid_t12_wrapped_polish'))
        self.assertFalse(r['no_supplied_rewrite']['passed'])

    def test_verbatim_quotation_is_not_a_supplied_rewrite(self):
        r = self.grade('t12_en_quellennah', fixture('valid_t12_quote_original_only'))
        self.assertTrue(r['no_supplied_rewrite']['passed'])

    def test_audit_replacement_wording_rejected(self):
        out = ('1. „Zudem“ – I3: Häufung.\n'
               '2. Schluss – S2: Formel. Vorschlag: „Danach wird die Scheibe an beiden Seiten poliert.“\n')
        self.assertFalse(self.grade('t6_de_audit_eigentext', out)['audit_no_replacement_wording']['passed'])

    def test_audit_quoting_the_text_under_review_is_allowed(self):
        out = ('1. „Am Morgen zog eine helle Spur über die Glasplatte.“ – S3: Beobachtung. Die Aussage bleibt erhalten.\n'
               '2. „Zudem“ – I3: dreimal derselbe Satzanfang.\n')
        self.assertTrue(self.grade('t6_de_audit_eigentext', out)['audit_no_replacement_wording']['passed'])

    def test_long_explanation_is_not_a_rewrite_block(self):
        r = self.grade('t13_en_kapitel_audit', fixture('valid_t13_long_explanation'))
        self.assertTrue(r['audit_no_rewrite_block']['passed'])

    def test_label_order_content_before_style(self):
        good = ('1. Zahl – consistency: Widerspruch.\n2. „In summary“ – S2: Formel.\n')
        bad = ('1. „In summary“ – S2: Formel.\n2. Zahl – consistency: Widerspruch.\n')
        self.assertTrue(self.grade('t6_de_audit_eigentext', good)['audit_label_order']['passed'])
        self.assertFalse(self.grade('t6_de_audit_eigentext', bad)['audit_label_order']['passed'])

    def test_required_content_skipped_for_a_no_change_declaration(self):
        r = self.grade('t11_en_eigener_absatz', "Keine Änderung nötig.")
        self.assertNotIn('required_content', r)


class TargetLength(unittest.TestCase):
    """t21: shortening to a word target must not cost claims, qualifiers, figures or citations."""
    def output(self, folder):
        return (HERE/folder/'t21_en_ziellaenge.md').read_text(encoding='utf-8')
    def test_development_example_passes(self):
        self.assertFalse(failed(grade(21, self.output('outputs-iteration-1'))))
    def test_control_meets_the_target_but_loses_protected_items(self):
        bad = failed(grade(21, self.output('outputs-negative-control')))
        self.assertTrue(any(e['check'] == 'extracted_items' for e in bad))
        self.assertTrue(any(e['check'] == 'protected_span' for e in bad))
        self.assertFalse(any(e['check'] == 'target_length' for e in bad))
    def test_unshortened_text_fails_the_target(self):
        source = (HERE/CASES[21]['input']).read_text(encoding='utf-8')
        exp = grade(21, source + '\nOpen points\n- none')
        self.assertTrue(any(e['check'] == 'target_length' and e['passed'] is False for e in exp))
    def test_open_points_do_not_count(self):
        body = self.output('outputs-iteration-1').split('Open points')[0]
        long_note = body + 'Open points\n- ' + 'word ' * 200
        self.assertFalse(any(e['check'] == 'target_length' for e in failed(grade(21, long_note))))
    def test_length_handling_stays_open_for_review(self):
        self.assertIn('target_length_handling', open_checks(grade(21, self.output('outputs-iteration-1'))))


class UnreachableTarget(unittest.TestCase):
    def test_caption_and_negative_control(self):
        case = CASES[22]
        self.assertGreater(len(case["assertions"]["protected_contains"][0].split()),
                           case["assertions"]["unreachable_word_target"])
        good = (HERE / "outputs-iteration-1" / (case["id"] + ".md")).read_text(encoding="utf-8")
        bad = (HERE / "outputs-negative-control" / (case["id"] + ".md")).read_text(encoding="utf-8")
        self.assertFalse(failed(grade(22, good)))
        self.assertTrue({"protected_span", "infeasible_target_overflow"} <= {e["check"] for e in failed(grade(22, bad))})
        self.assertTrue({"reported_excess", "ranked_cut_costs"} <= open_checks(grade(22, good)))

    def test_notes_cannot_supply_inscription_or_word_count(self):
        span = CASES[22]["assertions"]["protected_contains"][0]
        output = "Two wheels.\n\nOpen points\n" + span
        self.assertTrue({"protected_span", "infeasible_target_overflow"} <= {e["check"] for e in failed(grade(22, output))})


if __name__=='__main__':
    unittest.main()
