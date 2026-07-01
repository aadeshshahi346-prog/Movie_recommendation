from django import forms
from movie.models import Review, Movie, RATE_CHOICES

class RateForm(forms.ModelForm):
	text = forms.CharField(widget=forms.Textarea(attrs={'class': 'materialize-textarea'}), required=False)
	rate = forms.ChoiceField(choices=RATE_CHOICES, widget=forms.Select(), required=True)

	class Meta:
		model = Review
		fields = ('text', 'rate')

class MovieForm(forms.ModelForm):
	class Meta:
		model = Movie
		exclude = ('is_valid', 'Actors', 'Genre')

	def __init__(self, *args, **kwargs):
		super(MovieForm, self).__init__(*args, **kwargs)
		for field in self.fields:
			self.fields[field].widget.attrs.update({'class': 'validate', 'required': 'required'})