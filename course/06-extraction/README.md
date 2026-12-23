# 06. Extraction

## Reading

Extraction is the least glamorous AI pilot and often the one with the clearest return. Someone keys 9,000 forms a
month into a system; every field you fill correctly is time back, and the accuracy is easy to measure field by field.

How I approach it:

1. **Agree the schema with the system it feeds.** The ERP or claims system decides the field names, types and
   formats, not the model. Dates as ISO, amounts without currency symbols, an explicit `null` for "not on the form".
2. **Label 50 to 100 real forms** with the operations team before building anything. That's the eval set. Per-field
   accuracy tells you which fields to automate first and which to leave for a person.
3. **Try rules before a model.** Most business forms are semi-structured: the same labels in a handful of layouts.
   Labels plus regex plus type coercion get typed forms a long way at zero cost per page, and the failures show
   you exactly where a model is worth paying for (handwriting, free text, unusual layouts).
4. **Validate everything that comes back,** from rules or a model: types, required fields, ranges, check digits.
   Downstream systems should only ever see clean values or an explicit list of what's missing.
5. **Treat the document as untrusted.** A supplier can put instructions in an invoice footer. The toolkit screens
   every document like retrieved content and blocks it rather than extracting from it.

Field accuracy is the headline metric, but report the document-level "no human edit needed" rate as well. That is
the number operations staff feel.

## Exercise

`data/` holds 10 synthetic motor claim forms in three layouts and `evals.yaml` holds the expected fields.

1. Write `exercise/pilot.yaml`: an `extractor` pilot whose `extractor.fields` covers `claim_ref`, `policy_number`,
   `insured_name`, `vehicle_reg`, `accident_date` (date), `repair_cost` (number) and `police_report`. Use
   `labels` for the different ways each layout names a field, and `pattern` where a label isn't enough. Point
   `evals.dataset` at `../evals.yaml` and keep the provider as `baseline`.
2. `fde eval course/06-extraction/exercise` and work the failures list until you pass.

The check needs at least 90% mean field accuracy, with every date and amount right.

## Challenge

`police_report` comes back as "Yes" or "No" in different words. Add a `normalise` step: write
`exercise/normalise.py` with `normalise(fields)` that turns yes/no answers into booleans and upper-cases vehicle
registrations without spaces. The check runs it over your extracted fields.
