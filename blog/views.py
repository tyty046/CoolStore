from django.shortcuts import render



def home(request):
    news = [
        {
            'title': 'Наша первая статья',
            'text': 'Полный текст статьи',
            'date': '10 января 2100 года',
        },
        {
            'title': 'Наша первая статья',
            'text': 'Полный текст статьи',
            'date': '10 января 2100 года',
            'avtor': 'Джон',
        }
    ]

    data = {
        'news': news, 
        'title': 'Главная страница'
    }

    return render(request, 'blog/home.html', data)

def contacti(request):
    return render(request, 'blog/contacti.html', {'title': 'Товары'})