from django.shortcuts import render

# Create your views here.
def home(request):
    return render(request, 'pages/home.html')

def registry(request):
    return render(request, 'pages/registry.html')

def records(request):
    pass

def about(request):
    return render(request, 'pages/about.html')