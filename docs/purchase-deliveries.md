# Purchases delivered in several transactions

A purchase can reach Museum custody in one transfer or in several batches. The [accession standard](accession-standard.md) still requires evidence of each transfer and a separate basis for title. One payment can cover all the deliveries.

## Record each delivery

1. In the [acquisition authorization](../schemas/acquisition-authorization.schema.json), add one entry to `custody_receipts` per transaction. Each entry lists the objects and their log indices. Its transfer count must equal the number of logs. Each object must appear exactly once.
2. For a single delivery, keep `common_receipt` in the [provenance schedule](../schemas/transaction-provenance.schema.json). For several deliveries, use `delivery_receipts` instead. Each entry has the same fields as a common receipt. Its `log_indices` map covers only the objects in that transaction. The schedule must cover the whole lot, and each object's Museum receipt event must match its delivery.
3. In the [accession register](../schemas/accession-register.schema.json), report a split delivery in `receipt_events`. Enter one row per token with its token ID, log index and a transfer count of one. For a transaction carrying three tokens, three register rows refer to one authorization receipt with a transfer count of three.
4. Bind each object's title in the certificate and work description to its own transfer transaction, block, sender and recipient. Record the same transaction, block and log index in the work's custody evidence. A complete split purchase requires the certificate and a work description for every object.

## How to distinguish events

On Ethereum, a [log index](https://ethereum.org/developers/docs/apis/json-rpc/#eth_getfilterchanges) identifies a position within a block. Two deliveries in successive blocks can both use log 0. Two transfers in the same block must have different indices, even if they belong to different transactions. The Museum matches each object to its receipt by transaction hash and log index and checks that the block evidence agrees across deliveries.

The [purchase tests](../tests/test_purchase_acquisition.py) exercise both receipt formats with synthetic records. Existing single-delivery schedules need no migration.
