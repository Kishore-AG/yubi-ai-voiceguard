import csv
import json
import pathlib
import unittest

from jsonschema import Draft202012Validator, ValidationError

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCHEMAS = ROOT / "docs" / "data" / "contracts" / "schemas"

def load_schema(name):
    schema = json.loads((SCHEMAS / name).read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return schema

def valid(schema, value):
    Draft202012Validator(schema).validate(value)

def nemotron_fixture():
    return {"id":"sample-1","response":None,"prompt_label":"unsafe","response_label":None,"violated_categories":None,"prompt_label_source":"human","response_label_source":None,"prompt":"Example prompt","audio_filename":"sample.wav","audio_duration_seconds":1.25,"speaker_name":"Speaker A","speaker_native_language":"English"}

def icfd_fixture():
    return {"session_id":17,"transcript":[{"speaker":"Agent","text":"Example turn","timestamp_end":1.2}],"final_verdict":"YES","release_metadata":{"conversation_uid":"uid-1","split":"train"}}

def chunk_fixture():
    return {"dataset":"ICFD-31k","release_version":"1","split":"train","domain":"bank_payment_fraud","source_batch":"batch-a","source_file_stem":"file-a","chunk_file":"chunk-a","conversation_uid":"uid-1","session_id":17,"chunk_timestamp":3,"final_verdict":"YES","slow_thinking_rationale":"rationale","cumulative_text":"text","cumulative_transcript_json":"[]","cumulative_audio_analysis_json":"{}","scenario_info_json":"{}","scenario_id":1,"case_type":"Clear Fraud","combination_key":"key","multiplier_round":1,"generated_at":None}

def evidence_fixture():
    return {"contract_version":"1.0.0","source_dataset":"icfd-31k","source_record_id":"uid-1","source_field_path":"transcript[0].text","evidence_kind":"text","raw_value":"Example turn","label_scope":"turn","time":{"value":1.2,"unit":"seconds"},"source_file":"source_conversations/train-00000-of-00010.jsonl.zst","source_row_index":0}

class ContractTests(unittest.TestCase):
    def test_all_schemas_are_valid(self):
        for name in ("nemotron-record.schema.json","icfd-source-conversation.schema.json","icfd-stream-chunk.schema.json","audit-evidence.schema.json"):
            with self.subTest(schema=name): load_schema(name)

    def test_valid_source_fixtures(self):
        valid(load_schema("nemotron-record.schema.json"),nemotron_fixture())
        valid(load_schema("icfd-source-conversation.schema.json"),icfd_fixture())
        valid(load_schema("icfd-stream-chunk.schema.json"),chunk_fixture())
        valid(load_schema("audit-evidence.schema.json"),evidence_fixture())

    def test_nemotron_rejects_unknown_label(self):
        row=nemotron_fixture(); row["prompt_label"]="fraud"
        with self.assertRaises(ValidationError): valid(load_schema("nemotron-record.schema.json"),row)

    def test_icfd_requires_conversation_uid_and_split(self):
        row=icfd_fixture(); del row["release_metadata"]["conversation_uid"]
        with self.assertRaises(ValidationError): valid(load_schema("icfd-source-conversation.schema.json"),row)

    def test_icfd_preserves_unrecognized_source_keys(self):
        row=icfd_fixture(); row["chunk_level_analysis!"]=[]
        valid(load_schema("icfd-source-conversation.schema.json"),row)

    def test_chunk_final_verdict_is_not_free_text(self):
        row=chunk_fixture(); row["final_verdict"]="payment details shared"
        with self.assertRaises(ValidationError): valid(load_schema("icfd-stream-chunk.schema.json"),row)

    def test_evidence_requires_provenance_path(self):
        row=evidence_fixture(); del row["source_field_path"]
        with self.assertRaises(ValidationError): valid(load_schema("audit-evidence.schema.json"),row)

    def test_local_source_samples_when_available(self):
        nem_csv=pathlib.Path(r"D:\YUBI\notebooks\data\voiceguard\nemotron\metadata.csv")
        icfd_dir=pathlib.Path(r"D:\YUBI\notebooks\data\voiceguard\icfd")
        if nem_csv.exists():
            with nem_csv.open(encoding="utf-8-sig",newline="") as f:
                row=next(csv.DictReader(f))
            for k,v in row.items():
                if v=="": row[k]=None
            # Convert numeric duration, but do not print the sample's text.
            row["audio_duration_seconds"]=float(row["audio_duration_seconds"])
            valid(load_schema("nemotron-record.schema.json"),row)
        source_dir=icfd_dir/"source_conversations"
        files=sorted(source_dir.glob("*.jsonl.zst"))
        if files:
            try:
                import zstandard
                import io
                with files[0].open("rb") as compressed:
                    with zstandard.ZstdDecompressor().stream_reader(compressed) as reader:
                        line=next(line for line in io.TextIOWrapper(reader,encoding="utf-8") if line.strip())
                valid(load_schema("icfd-source-conversation.schema.json"),json.loads(line))
            except ImportError:
                self.skipTest("zstandard is unavailable")
        parquet_dir=icfd_dir/"streaming_chunks"
        parquet_files=sorted(parquet_dir.glob("*.parquet"))
        if parquet_files:
            try:
                import pyarrow.parquet as pq
                row=pq.read_table(parquet_files[0]).slice(0,1).to_pylist()[0]
                valid(load_schema("icfd-stream-chunk.schema.json"),row)
            except ImportError:
                self.skipTest("pyarrow is unavailable")

if __name__ == "__main__": unittest.main()
