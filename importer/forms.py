from django import forms

MAX_UPLOAD_SIZE = 50 * 1024 * 1024


class HRISUploadForm(forms.Form):
    file = forms.FileField(label="Employee CSV")

    def clean_file(self):
        uploaded_file = self.cleaned_data["file"]
        if not uploaded_file.name.lower().endswith(".csv"):
            raise forms.ValidationError("Please upload a file with a .csv extension.")
        if uploaded_file.size > MAX_UPLOAD_SIZE:
            raise forms.ValidationError("The CSV must be 50 MB or smaller.")
        return uploaded_file
