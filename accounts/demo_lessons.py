LESSONS = {
    "Writing better reports": [
        ("Planning a report", """A report answers one question for one reader. Before you write, finish these two sentences on paper.

The reader is ...
After reading, they should be able to decide ...

# Put the answer first

Most readers stop after the first page, so the first paragraph holds the result. The details that prove it come after.

    1. Result: what you found, in two sentences
    2. How you found it: data and method
    3. Details: tables, tests, screenshots
    4. What to do next

# Try it

Take your last lab report and write only its first paragraph again. If the result is not in the first two sentences, move it there."""),
        ("Clear sentences", """A clear sentence has a person or a thing that does something. Find the real verb and make it the main verb.

    Before: An analysis of the results was performed by the team.
    After:  The team analyzed the results.

# Cut empty words

These phrases add length and no meaning.

    due to the fact that   ->  because
    in order to            ->  to
    at this point in time  ->  now

Keep one idea in each sentence. If a sentence has two commas and an `and`, it is usually two sentences.

# Try it

Rewrite this sentence in ten words or fewer: "It should be noted that there was a significant increase in the number of users during the month of March." """),
        ("Editing your draft", """Writing and editing are two jobs. Finish the draft first, take a break, then edit in three separate passes.

# Pass 1: order

Read only the headings and the first sentence of each paragraph. They should tell the whole story alone. Move or delete the ones that do not fit.

# Pass 2: sentences

Read the text aloud. Where you run out of breath, split the sentence. Where you stumble, use simpler words.

# Pass 3: details

Check numbers, names, dates and figure captions. Search for the words you often get wrong.

# Try it

Edit one page and count the words before and after. A good edit usually removes about one word in five."""),
    ],
    "Professional email in English": [
        ("Structure of an email", """A useful email has five short parts. The reader should know what you want before scrolling.

    Subject: Question about the Django project deadline
    Dear Dr. Salem,
    I am a student in your Advanced Web course, section 2.
    Could you confirm if the deadline is January 5 at midnight?
    Thank you for your time.
    Khaled Aziz

# The subject line

Write the topic and the action, like `Request for a meeting on Monday`. Subjects such as `Hello` or `Important` are often ignored.

# Try it

Write a subject line for an email that asks to change your lab group."""),
        ("Useful phrases", """Learn a few safe phrases and reuse them.

# Asking

    Could you please send me the slides from Tuesday?
    I would like to ask about the second question.

# Sending a file

    I have attached my report.
    Please find the updated version attached.

# Apologizing

    I am sorry for the late reply.
    I apologize for missing the meeting on Sunday.

`Could you` is more polite than `can you`, and both are better than `I want`.

# Try it

Ask a company if they accept summer interns, using one phrase from the first group."""),
        ("Common mistakes", """These five mistakes appear in most student emails.

    1. "Dear Mr. Ahmad Salem"   ->  "Dear Mr. Salem"
    2. "I send you the file"    ->  "I have attached the file"
    3. "I am waiting your reply" -> "I look forward to your reply"
    4. "Please advice"          ->  "Please advise"
    5. No subject at all        ->  always write one

# Tone

Writing in capital letters looks like shouting. One question mark is enough, and exclamation marks are rarely needed at work.

# Try it

Open your last sent email and check it against the list."""),
    ],
    "Discrete math for IT students": [
        ("Logic", """A proposition is a sentence that is either true or false. We combine propositions with `and`, `or` and `not`, exactly like conditions in code.

    p      q      p and q    p or q
    true   true   true       true
    true   false  false      true
    false  true   false      true
    false  false  false      false

# De Morgan's laws

    not (p and q)  =  (not p) or (not q)
    not (p or q)   =  (not p) and (not q)

They help you simplify an `if`. The condition `not (age < 18 or banned)` is the same as `age >= 18 and not banned`.

# Try it

Build the truth table of `p and not q`."""),
        ("Sets", """A set is a collection without order and without repeats. If A = {1, 2, 3} and B = {3, 4}, then:

    union         A | B = {1, 2, 3, 4}
    intersection  A & B = {3}
    difference    A - B = {1, 2}

Python uses the same symbols, so you can check your answers.

    a = {1, 2, 3}
    b = {3, 4}
    print(a & b)

# Counting a union

    |A or B| = |A| + |B| - |A and B|

We subtract the shared part because it was counted twice.

# Try it

In a class of 30, 18 study Python and 15 study Java. Everyone studies at least one. How many study both?"""),
        ("Relations", """A relation connects elements of a set. Three properties matter most.

    reflexive   every x is related to itself
    symmetric   if x is related to y, then y is related to x
    transitive  if x to y and y to z, then x to z

A relation with all three is an equivalence relation. It splits the set into groups.

# Example

"Has the same remainder when divided by 3" is an equivalence relation on whole numbers. It gives three groups: remainders 0, 1 and 2.

"Is less than" is transitive, but it is not reflexive and not symmetric.

# Try it

Which properties does "is a friend of" have? Give an example that breaks one of them."""),
        ("Counting", """If one choice has m options and the next has n, together they have m x n options.

A password of 4 digits has 10 x 10 x 10 x 10 = 10000 possibilities.

# Order matters or not

    Order matters:   n! / (n - k)!
    Order does not:  n! / (k! (n - k)!)

Choosing a president and a deputy from 5 people: 5 x 4 = 20 ways.
Choosing a team of 2 from 5 people: 20 / 2 = 10 ways.

# Try it

How many different teams of 3 can you choose from 6 students?"""),
    ],
    "Calculus 1 made simple": [
        ("Functions and graphs", """A function gives one output for each input. The graph is every point (x, f(x)).

    f(x) = x^2 - 4

    f(0) = -4
    f(2) = 0
    f(3) = 5

# Reading a graph

Where the graph crosses the x axis, the output is zero. For this function that happens at x = 2 and x = -2.

A vertical line may touch the graph of a function only once. If it touches twice, the graph is not a function.

# Try it

Find the points where f(x) = x^2 - 9 crosses the x axis, then sketch it."""),
        ("Limits", """A limit describes where f(x) is heading as x gets close to a number, even if f is not defined there.

    f(x) = (x^2 - 1) / (x - 1)

At x = 1 this is 0 / 0, so we cannot just substitute. Factor first.

    (x - 1)(x + 1) / (x - 1) = x + 1

As x goes to 1, x + 1 goes to 2, so the limit is 2.

# When there is no limit

If the left side and the right side head to different numbers, the limit does not exist. An example is |x| / x at x = 0: it is -1 on the left and 1 on the right.

# Try it

Find the limit of (x^2 - 9) / (x - 3) as x goes to 3."""),
        ("Derivative rules", """The derivative is the slope of the curve at a point. Four rules cover most exercises.

    power      (x^n)'   = n x^(n-1)
    sum        (f + g)' = f' + g'
    product    (f g)'   = f' g + f g'
    chain      f(g(x))' = f'(g(x)) g'(x)

# Example

    f(x)  = 3x^2 + 5x
    f'(x) = 6x + 5

At x = 1 the slope is 11, so the curve is going up steeply there.

# Example with the chain rule

    f(x)  = (2x + 1)^3
    f'(x) = 3(2x + 1)^2 x 2 = 6(2x + 1)^2

# Try it

Find the derivative of x^3 - 4x and the slope at x = 2."""),
        ("Applications of derivatives", """At the highest or lowest point of a smooth curve the slope is zero. So we solve f'(x) = 0.

# Example

You have 40 meters of fence for a rectangle. Which size gives the largest area?

    width  = x
    length = 20 - x
    A(x)   = x(20 - x) = 20x - x^2
    A'(x)  = 20 - 2x

A'(x) = 0 gives x = 10, so the best shape is a 10 by 10 square with area 100.

# Maximum or minimum

The second derivative is -2. It is negative, so this point is a maximum.

# Try it

Repeat the example when one side is a wall and needs no fence."""),
    ],
    "Linear algebra basics": [
        ("Vectors", """A vector is a list of numbers. In two dimensions you can draw it as an arrow from the origin.

    u = (3, 1)
    v = (1, 2)
    u + v = (4, 3)
    2u    = (6, 2)

Adding two vectors means walking along the first arrow, then along the second.

# Length and dot product

    |u|   = sqrt(3^2 + 1^2) = sqrt(10)
    u . v = 3 x 1 + 1 x 2 = 5

If the dot product is zero, the two vectors are perpendicular.

# Try it

Find a vector that is perpendicular to (2, 3)."""),
        ("Matrices", """A matrix is a table of numbers. Multiplying a matrix by a vector gives a new vector.

    | 2  0 |   | 3 |   | 2 x 3 + 0 x 1 |   | 6 |
    | 0  1 | x | 1 | = | 0 x 3 + 1 x 1 | = | 1 |

Each row of the matrix meets the vector and produces one number. This matrix stretches everything to twice its width.

# Order matters

A x B is usually different from B x A. The number of columns of A must equal the number of rows of B.

# Try it

Multiply the matrix with rows (0, 1) and (1, 0) by the vector (3, 1). What does this matrix do?"""),
        ("Solving systems", """Two equations with two unknowns are two lines. The solution is the point where they meet.

    x + y  = 5
    2x - y = 1

Add the equations and y disappears.

    3x = 6
    x  = 2
    y  = 3

# Elimination

For larger systems do the same thing row by row. Use one equation to remove a variable from the others, then solve from the bottom up.

If you reach 0 = 0, there are endless solutions. If you reach 0 = 4, there are none.

# Try it

Solve x + 2y = 8 and 3x - 2y = 0."""),
        ("Determinants", """The determinant of a 2 by 2 matrix is one number that tells you how much the matrix scales area.

    | a  b |
    | c  d |    det = ad - bc

    | 3  1 |
    | 2  4 |    det = 3 x 4 - 1 x 2 = 10

This matrix makes every area ten times larger.

# When it is zero

A zero determinant means the matrix flattens the plane into a line. Such a matrix has no inverse, and its system has no single solution.

# Try it

For which value of k does the matrix with rows (2, k) and (1, 3) have no inverse?"""),
    ],
    "REST APIs with Django REST Framework": [
        ("Why an API", """A website returns HTML for people. An API returns data for programs, such as a mobile app.

    GET /api/courses/2/

    {
        "id": 2,
        "title": "Professional email in English",
        "level": "beginner",
        "price": "5.00"
    }

# Methods and status codes

    GET     read              200
    POST    create            201
    bad data                  400
    not logged in             401
    not allowed               403
    not found                 404

A good API uses these codes correctly, so the app knows what happened without reading the text.

# Try it

Open `/api/courses/` on this site in your browser and find the number of lessons in each course."""),
        ("Serializers", """A serializer turns a model object into JSON, and turns JSON back into checked data.

    class CourseSerializer(serializers.ModelSerializer):
        class Meta:
            model = Course
            fields = ["id", "title", "level", "price"]

# Checking input

    def validate_price(self, price):
        if price < 0:
            raise serializers.ValidationError("Price cannot be negative.")
        return price

If a check fails, the client gets status 400 with your message.

List the fields by name. With `"__all__"` a new private column would become public without anyone noticing.

# Try it

Add the tutor's full name to the serializer with `source="tutor.get_full_name"`."""),
        ("Generic views", """Most endpoints do the same few things, so the framework has ready classes for them.

    class CourseList(generics.ListAPIView):
        queryset = Course.objects.filter(is_published=True)
        serializer_class = CourseSerializer

`ListAPIView` answers GET with a list. `RetrieveAPIView` returns one object. `ListCreateAPIView` also accepts POST.

# Filtering by the user

    def get_queryset(self):
        return Booking.objects.filter(student=self.request.user)

With this method each student sees only their own bookings.

# Try it

Which class would you use for a page that shows one course and nothing else?"""),
        ("Permissions", """A permission class answers one question: may this user do this?

    class IsStudent(permissions.BasePermission):
        def has_permission(self, request, view):
            user = request.user
            return user.is_authenticated and user.profile.role == "student"

Then add it to the view.

    class BookingList(generics.ListCreateAPIView):
        permission_classes = [IsStudent]

Hiding a button in the app protects nothing. Anyone can send the request by hand, so the server has to check.

# Try it

Send a POST to `/api/bookings/` without logging in and read the status code."""),
        ("Token authentication", """A mobile app has no login page with cookies. It sends the password once, receives a token, and sends that token with each request.

    curl -X POST -d "username=student&password=..." /api/token/

    {"token": "9f3c..."}

    curl -H "Authorization: Token 9f3c..." /api/bookings/

# Keep it safe

A token works like a password. Use HTTPS, never put it in a URL, and delete it when the user logs out.

# Try it

Ask for a token with a wrong password. Which status code do you get?"""),
    ],
    "Python from zero": [
        ("Installing Python", """Download Python from python.org. On Windows, tick "Add python.exe to PATH" before you press Install.

Open a terminal and check it.

    python --version

# Your first program

Create a file called `hello.py` with one line.

    print("Hello from Gaza")

Run it from the same folder.

    python hello.py

# Try it

Change the program so it prints your name on one line and your university on the next."""),
        ("Variables and types", """A variable is a name for a value. Python finds the type by itself.

    name = "Yara"
    age = 20
    height = 1.65
    is_student = True

# Text and numbers do not mix

    age = input("How old are you? ")
    print(int(age) + 1)

`input` always returns text, so `int(...)` turns it into a number first. Without it Python raises a TypeError.

# Try it

Ask the user for two numbers and print their sum."""),
        ("If statements", """An `if` runs a block only when its condition is true. The block is the part that is indented.

    grade = 72

    if grade >= 90:
        print("Excellent")
    elif grade >= 60:
        print("Passed")
    else:
        print("Try again")

Python checks from top to bottom and stops at the first true condition, so put the strictest one first.

# Comparing

`==` compares two values and `=` stores a value. Mixing them up is the most common mistake here.

# Try it

Print "even" or "odd" for a number. The remainder operator is `%`."""),
        ("Loops", """A `for` loop repeats a block once for each item.

    for name in ["Yara", "Khaled", "Rami"]:
        print("Hello " + name)

A `while` loop repeats its block for as long as the condition is true.

    count = 3
    while count > 0:
        print(count)
        count = count - 1

# A loop that never stops

If you forget the last line, `count` stays 3 and the loop runs forever. Press Ctrl + C to stop it. Something inside a `while` has to change its condition.

# Try it

Print the numbers from 1 to 10, then only the even ones."""),
        ("Functions", """A function is a named block that you can use again. It takes inputs and returns one result.

    def average(numbers):
        return sum(numbers) / len(numbers)

    print(average([80, 90, 100]))

# Return is not print

`print` shows a value on the screen. `return` gives it back to the code, so you can store it or use it in another step.

    result = average([80, 90, 100])
    if result > 85:
        print("Well done")

# Try it

Write a function that takes a price and a discount percentage and returns the new price."""),
        ("Lists and dictionaries", """A list keeps values in order. You reach an item by its position, starting from 0.

    grades = [80, 95, 70]
    print(grades[0])
    grades.append(88)

A dictionary keeps pairs. You reach a value by its key.

    student = {"name": "Yara", "level": 3}
    print(student["name"])
    student["level"] = 4

# Which one

Use a list for many things of the same kind. Use a dictionary for the details of one thing.

# Try it

Make a dictionary of three students and their grades, then print each name with its grade."""),
    ],
    "Django for beginners": [
        ("Project and apps", """A project is the whole website. An app is one part of it, such as courses or bookings.

    pip install django
    django-admin startproject mysite
    cd mysite
    python manage.py startapp courses
    python manage.py runserver

Open `http://127.0.0.1:8000` and you should see the welcome page.

# Tell Django about the app

    INSTALLED_APPS = [
        "django.contrib.admin",
        "courses",
    ]

If you forget this step, Django does not find your models or templates.

# Try it

Create a second app called `accounts` and add it to the list."""),
        ("Models and migrations", """A model is a Python class that becomes a table. Each attribute becomes a column.

    class Course(models.Model):
        title = models.CharField(max_length=120)
        price = models.DecimalField(max_digits=7, decimal_places=2)
        tutor = models.ForeignKey(User, on_delete=models.CASCADE)

# Two commands

    python manage.py makemigrations
    python manage.py migrate

The first writes a file that describes the change. The second applies it to the database. Run both each time you change a model.

# Using it

    Course.objects.create(title="Python", price=0, tutor=user)
    Course.objects.filter(price=0)

# Try it

Add a `level` field with a default value and create the migration."""),
        ("Views and URLs", """A view receives a request and returns a response. A URL decides which view runs.

    def course_list(request):
        courses = Course.objects.filter(is_published=True)
        return render(request, "course_list.html", {"courses": courses})

    urlpatterns = [
        path("courses/", views.course_list, name="course_list"),
        path("courses/<int:pk>/", views.course_detail, name="course_detail"),
    ]

`<int:pk>` takes the number from the address and passes it to the view.

    def course_detail(request, pk):
        course = get_object_or_404(Course, pk=pk)
        return render(request, "course_detail.html", {"course": course})

# Try it

Add a page at `/about/` that shows your name."""),
        ("Templates and inheritance", """The navbar and footer are the same on every page, so write them once in `base.html` and leave a hole for the content.

    <nav>...</nav>
    {% block content %}{% endblock %}
    <footer>...</footer>

Every other page fills the hole.

    {% extends "base.html" %}
    {% block content %}
        {% for course in courses %}
            <h2>{{ course.title }}</h2>
        {% endfor %}
    {% endblock %}

# Links and filters

    <a href="{% url 'course_detail' course.pk %}">Open</a>
    {{ course.created_at|date:"j M Y" }}

Use `{% url %}` with the name of the URL. If you change the address later, the links still work.

# Try it

Show "No courses yet" when the list is empty, with `{% empty %}`."""),
        ("Forms and validation", """A form shows the inputs, checks them and gives you clean data.

    class CourseForm(forms.ModelForm):
        class Meta:
            model = Course
            fields = ["title", "price"]

        def clean_price(self):
            price = self.cleaned_data["price"]
            if price < 0:
                raise forms.ValidationError("Price cannot be negative.")
            return price

# In the view

    form = CourseForm(request.POST)
    if form.is_valid():
        form.save()
        return redirect("course_list")

Always redirect after saving. Without it, refreshing the page sends the form again.

Put `{% csrf_token %}` inside each form. It stops other websites from sending the form for your user.

# Try it

Reject titles that are shorter than four letters."""),
        ("Deploying", """Your computer is not a server, so the project moves to a host such as PythonAnywhere.

# Before you upload

    DEBUG = False
    ALLOWED_HOSTS = ["yourname.pythonanywhere.com"]

Keep `SECRET_KEY` and passwords in a `.env` file and list that file in `.gitignore`.

# On the server

    git clone https://github.com/you/mysite.git
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py collectstatic

`collectstatic` copies your CSS and images into one folder, and the host serves that folder. If the site opens without styles, this step is usually the reason.

# Try it

Turn `DEBUG` off on your computer and open a wrong address. Which page do you see?"""),
    ],
}
