"""Prepare and instrument a local overlay from the byte-verified shipped OCI source layer."""
import argparse
import hashlib
from pathlib import Path
import tarfile

SOURCE_LAYER = "bb1d46ecfc64ebac56692040e5c65e8ebbb7066ca1a6a41efb0333560d039092"
SERVE_HASH = "041c60d73420565a054686a9c7b3dd12ebb73c25a46f79415e39532638f8ab20"
WRAPPER_HASH = "eb71489b8c891a1e7675eef40959a7c43445b75c500513ac5e471ee6edce20e0"
ROOT = "opt/openpi-comet/"


def replace_once(content, old, new):
    if content.count(old) != 1:
        raise ValueError(f"Could not identify exact instrumentation site {old!r}")
    return content.replace(old, new, 1)


def prepare(layer, output):
    if hashlib.sha256(layer.read_bytes()).hexdigest() != SOURCE_LAYER:
        raise ValueError("Wrong shipped source layer")
    with tarfile.open(layer) as archive:
        def load(relative, digest):
            with archive.extractfile(ROOT + relative) as file:
                content = file.read()
            if hashlib.sha256(content).hexdigest() != digest:
                raise ValueError(f"Source mismatch for {relative}")
            return content.decode()

        server = load("scripts/serve_b1k.py", SERVE_HASH)
        wrapper = load("src/openpi/shared/eval_b1k_wrapper.py", WRAPPER_HASH)

    server = replace_once(server, "                phase_plans=_plans,", "                phase_plans=None,")
    wrapper = replace_once(wrapper, "import logging\n", "import logging\nimport os\n")
    marker = "    def _act_single(self, input_obs):\n"
    logger = '''    def _stage1_trace(self, kind, inference_prompt=None):
        if not os.environ.get("STAGE1_TRACE_FILE"):
            return
        if kind == "inference":
            self._stage1_action_origin = self._stage1_request
            self._stage1_action_prompt = inference_prompt
        origin = None if kind == "warmup" else self._stage1_action_origin
        consumed = None if kind == "warmup" else self._stage1_action_prompt
        row = {"control_tick": self._stage1_request, "routed_prompt": self._oracle_subtask,
               "inference_prompt": inference_prompt, "action_origin_tick": origin,
               "consumed_prompt": consumed, "kind": kind}
        with open(os.environ["STAGE1_TRACE_FILE"], "a") as file:
            file.write(json.dumps(row) + "\\n")

'''
    wrapper = replace_once(wrapper, marker, logger + marker)
    begin = "    def _act_single(self, input_obs):\n        self._task_from_obs(input_obs)\n"
    wrapper = replace_once(wrapper, begin, begin + '''
        if os.environ.get("STAGE1_TRACE_FILE"):
            if self._planner is not None:
                raise RuntimeError("Stage 1 client prompt override is inactive")
            self._stage1_request = getattr(self, "_stage1_request", 0) + 1
''')
    warmup = '                return torch.from_numpy(_hold_action(input_obs["robot_r1::proprio"]))\n'
    wrapper = replace_once(wrapper, warmup, '                self._stage1_trace("warmup")\n' + warmup)
    queued = '                final_action = self.action_queue.popleft()[None]\n                return torch.from_numpy(final_action)\n'
    wrapper = replace_once(wrapper, queued, queued.replace("                return", '                self._stage1_trace("queued")\n                return'))
    infer = "        if self._defer_inference:\n            raise _DeferredInference(batch)\n        try:\n"
    wrapper = replace_once(wrapper, infer, infer + '            self._stage1_trace("inference", batch.get("prompt"))\n')

    replacements = {"serve_b1k.py": server, "eval_b1k_wrapper.py": wrapper}
    for name, content in replacements.items():
        compile(content, name, "exec")
    output.mkdir()
    for name, content in replacements.items():
        (output / name).write_text(content)
        print(hashlib.sha256(content.encode()).hexdigest(), name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_layer", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    prepare(args.source_layer, args.output)
