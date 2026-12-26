from django.templatetags.static import static

DRAWINGS = {
    "programming": 3,
    "web-development": 3,
    "mathematics": 3,
    "languages": 3,
    "design": 3,
}


def drawing_for(course):
    slug = course.category.slug
    if slug not in DRAWINGS:
        return static("img/covers/other-1.png")
    number = course.pk % DRAWINGS[slug] + 1
    return static("img/covers/" + slug + "-" + str(number) + ".png")


def cover_for(course):
    if course.cover:
        return course.cover.url
    return drawing_for(course)
