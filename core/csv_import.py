import csv
import io


def import_csv(upload, form_class, user, unique_field):
    """Validate CSV rows with the same form used for individual records."""
    raw = upload.read()
    try:
        content = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        content = raw.decode("iso-8859-1")

    reader = csv.DictReader(io.StringIO(content, newline=""), strict=True)
    if not reader.fieldnames:
        raise ValueError("The CSV file must contain a header row.")
    headers = [header.strip().lower() for header in reader.fieldnames]
    if len(headers) != len(set(headers)) or "" in headers:
        raise ValueError("CSV headers must be nonempty and unique.")
    required = {name for name, field in form_class().fields.items() if field.required}
    missing = required.difference(headers)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}.")
    reader.fieldnames = headers

    records = []
    errors = []
    successful = []
    seen_ids = set()
    for row_number, row in enumerate(reader, start=2):
        if None in row:
            errors.append({"row": row_number, "data": {}, "errors": {"row": "Too many columns."}})
            continue
        data = {key: value.strip() if value is not None else "" for key, value in row.items()}
        form = form_class(data)
        if form.is_valid():
            identifier = form.cleaned_data[unique_field]
            if identifier in seen_ids:
                errors.append({
                    "row": row_number, "data": data,
                    "errors": {unique_field: "Duplicate ID in this CSV file."},
                })
                continue
            seen_ids.add(identifier)
            record = form.save(commit=False)
            record.created_by = user
            records.append(record)
            successful.append({"row": row_number, "data": data})
        else:
            errors.append({
                "row": row_number, "data": data,
                "errors": {field: ", ".join(messages) for field, messages in form.errors.items()},
            })

    form_class._meta.model.objects.bulk_create(records)
    return {
        "successful_count": len(successful), "error_count": len(errors),
        "total_rows": len(successful) + len(errors), "error_records": errors,
        "successful_records": successful, "report_generated": True,
    }
