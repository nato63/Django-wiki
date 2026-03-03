import random
from django.shortcuts import render, redirect  # Combined import
from markdown2 import Markdown
from . import util

def index(request):
    """Home page with all entries"""
    return render(request, "encyclopedia/index.html", {
        "entries": util.list_entries()
    })

def entry(request, title):
    """A single display of encyclopedia entry"""
    # Getting content of the entry using a function
    content = util.get_entry(title)
    
    if content is None:
        return render(request, "encyclopedia/error.html", {
            "message": f"The requested page '{title}' was not found."
        })
    
    # Convert Markdown to HTML
    markdowner = Markdown()
    html_content = markdowner.convert(content)
    
    return render(request, "encyclopedia/entry.html", {
        "title": title,
        "content": html_content
    })  # Fixed indentation

def search(request):
    """Handle search queries from sidebar"""
    query = request.GET.get('q', '')
    
    if not query:
        return redirect('index')
    
    entries = util.list_entries()
    
    # Check for exact match (case insensitive)
    for entry in entries:
        if entry.lower() == query.lower():
            return redirect('entry', title=entry)
    
    # Find substring matches (case insensitive)
    results = [entry for entry in entries if query.lower() in entry.lower()]
    
    return render(request, "encyclopedia/search.html", {
        "query": query,
        "results": results
    })

def new_page(request):
    """Creating a new encyclopedia entry"""
    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        
        # Check entry existence
        if util.get_entry(title):
            return render(request, "encyclopedia/new.html", {
                "error": "An entry with this title already exists.",
                "title": title,
                "content": content
            })
        
        # Saving a new entry
        util.save_entry(title, content)
        return redirect('entry', title=title)

    return render(request, "encyclopedia/new.html")

def edit(request, title):
    """Edit an existing encyclopedia entry"""
    # Get existing content
    content = util.get_entry(title)
    
    # Check if entry exists
    if content is None:
        return render(request, "encyclopedia/error.html", {
            "message": f"Cannot edit '{title}' because it does not exist."
        })
    
    if request.method == 'POST':
        new_content = request.POST.get('content')
        util.save_entry(title, new_content)
        return redirect('entry', title=title)
    
    # GET request - show form with existing content
    return render(request, "encyclopedia/edit.html", {
        "title": title,
        "content": content
    })

def random_page(request):
    """Redirect to a random encyclopedia entry"""
    entries = util.list_entries()
    if entries:
        random_entry = random.choice(entries)
        return redirect('entry', title=random_entry)
    return redirect('index')