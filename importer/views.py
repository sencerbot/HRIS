"""HTTP boundary: upload, render a cached preview, and export its issues."""
import csv
import io
from uuid import uuid4

from django.core.cache import cache
from django.core.paginator import Paginator
from django.http import Http404, HttpResponse
from django.shortcuts import redirect, render

from .core.exceptions import CSVUploadError
from .core.processor import process_import
from .forms import HRISUploadForm

PREVIEW_CACHE_SECONDS = 15 * 60
PAGE_SIZE = 50


def upload_view(request):
    if request.method == "POST":
        form = HRISUploadForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded_file = form.cleaned_data["file"]
            try:
                result = process_import(uploaded_file.read())
            except CSVUploadError as exc:
                form.add_error("file", str(exc))
            else:
                preview_id = uuid4().hex
                cache.set(preview_id, result, timeout=PREVIEW_CACHE_SECONDS)
                return redirect("importer:preview", preview_id=preview_id)
    else:
        form = HRISUploadForm()

    return render(request, "importer/upload.html", {"form": form})


def preview_view(request, preview_id: str):
    result = cache.get(preview_id)
    if result is None:
        raise Http404("This preview has expired. Upload the CSV again to create a new preview.")

    issues_page = Paginator(result.issues, PAGE_SIZE).get_page(request.GET.get("issues"))
    managers_page = Paginator(result.managers, PAGE_SIZE).get_page(request.GET.get("managers"))
    cycles_page = Paginator(result.cycle_participants, PAGE_SIZE).get_page(request.GET.get("cycles"))
    roots_page = Paginator(result.root_employees, PAGE_SIZE).get_page(request.GET.get("roots"))

    return render(
        request,
        "importer/preview.html",
        {
            "result": result,
            "issues_page": issues_page,
            "managers_page": managers_page,
            "cycles_page": cycles_page,
            "roots_page": roots_page,
            "preview_id": preview_id,
        },
    )


def download_errors_view(request, preview_id: str):
    result = cache.get(preview_id)
    if result is None:
        raise Http404("This preview has expired. Upload the CSV again to create a new preview.")

    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(("source_row", "field", "error_code", "message"))
    for issue in result.issues:
        writer.writerow((issue.source_row, issue.field, issue.code, issue.message))

    response = HttpResponse(buffer.getvalue(), content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="hris-validation-errors.csv"'
    return response
