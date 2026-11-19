"""STEP 10 - Message Batches API: 50% cheaper, asynchronous, map results by custom_id.

Related: Questions 5, 6.
Run:   python 10_batch.py              -> create a new batch and wait for results
       python 10_batch.py <batch_id>   -> fetch results of an existing batch (if a previous run was interrupted)
Batches usually finish within minutes (at most 24h).
"""
import sys
import time
from pathlib import Path

from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
from anthropic.types.messages.batch_create_params import Request

from common import MODEL, client, get_text, header, note

REVIEWS = [
    "Fast delivery, carefully packed, will buy again!",
    "Product was defective and the shop hasn't replied in 3 days.",
    "It's okay, matches the description but a bit pricey.",
    "Amazing, quality exceeded my expectations.",
    "The color looks nothing like the photos, very disappointed.",
    "Average, nothing special.",
]
STATE_FILE = Path(__file__).with_name(".last_batch_id")

if len(sys.argv) > 1:
    batch_id = sys.argv[1]
else:
    header("CREATE BATCH")
    batch = client.messages.batches.create(requests=[
        Request(
            custom_id=f"review-{i:03d}",  # unique ID used to map results back
            params=MessageCreateParamsNonStreaming(
                model=MODEL, max_tokens=1000, output_config={"effort": "low"},
                messages=[{"role": "user", "content":
                           f"Classify the sentiment of this review. Answer with exactly one word: "
                           f"positive / negative / neutral.\n"
                           f"<review>{text}</review>"}],
            ),
        )
        for i, text in enumerate(REVIEWS)
    ])
    batch_id = batch.id
    STATE_FILE.write_text(batch_id)
    print("Batch ID:", batch_id, "| status:", batch.processing_status)

header("WAITING FOR THE BATCH (polling every 15s; Ctrl+C to stop, then rerun with the batch_id)")
while True:
    b = client.messages.batches.retrieve(batch_id)
    rc = b.request_counts
    print(f"  status={b.processing_status} processing={rc.processing} "
          f"succeeded={rc.succeeded} errored={rc.errored}")
    if b.processing_status == "ended":
        break
    time.sleep(15)

header("RESULTS")
order = []
labels = {}
for result in client.messages.batches.results(batch_id):
    order.append(result.custom_id)
    if result.result.type == "succeeded":
        labels[result.custom_id] = get_text(result.result.message).strip()
    else:
        labels[result.custom_id] = f"<{result.result.type}>"  # errored / canceled / expired

print("Order results came back in:", order)
note("The order is NOT guaranteed to match submission order -> always map by custom_id (Question 5).\n")
for i, text in enumerate(REVIEWS):
    cid = f"review-{i:03d}"
    print(f"{cid}: {labels.get(cid, '?'):10} <- {text}")
note("Batch: 50% cheaper, for work that doesn't need real-time results (evals, nightly jobs) - Question 6.")
