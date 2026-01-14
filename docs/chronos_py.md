<div style="text-align: justify;">

<center><h1> About </h1></center>

**Chronos** is a Python application designed to analyze trends in the course data from the following Community Colleges:
- **Cabrillo**
- **Hartnell**

The main structure of the application utilizes Python as the source code and SQLite as the database.
<center><h1> Documentation </h1></center>

## Initialization:
At the beginning of our script we initialize a connection to our SQLite database, containing the course data from Hartnell, Cabrillo, and also the chat
history from the user. Furthermore, we then pass in a general query to the *query* variable, in this case, all of the math courses. Afterwards,
we then load all of the rows from both tables into a single list, *loaded_data*. 
```python
# Connect to local SQLite DB
conn = sqlite3.connect("chronos.db")
# Instantiate cursor object to run queries.
crsr = conn.cursor()
# Select all rows from chronos db.
crsr.execute("pragma journal_mode=wal")
query = """
Select * from cabtest where SECTION_NAME like '%MATH%'
union 
select * from harttest where SECTION_NAME like '%MAT%';
"""
crsr.execute(query)
loaded_data = crsr.fetchall()

```
We also initialize important backend variables, the llm clients and *session_id*. *client_gemini* and *client_ollama* are the prompt managers for the 
respective llm and the *session_id* for the users current session, which we will later use in order to insert data into our database.
```python
session_id = str(uuid.uuid4())
ui.dark_mode(True)
```
<center><h2> UI Layout </h2></center>
A majority of the code after the variable initialization is focused on setting up the layout, theme, buttons, and appearance of our applications UI. The main library we use for all of the front-end elements is [NiceGUI](https://nicegui.io/). We have sectioned many of the elements into containers for functional purpose, such as toggling the *chat* elements when the user decides to go to the *history* section or rendering the *feedback* elements visible or not, as it we do not always want these elements to be visible, only when necessary. This section does not require much explanation, and all of the API documentation is listed on the NiceGUI website. The important section that originates from the UI will be all the functions attached to the UI elements such as button clicks, toggles, and switches, all of which is listed next.
<center><h2> Functions for Back-End </h2></center>

### handler():
The function responsible for a majority of the program is the *handler()* function. *handler()* is called when the *enter_btn* is pressed or the user 
clicks enter on the *input_box* with a value passed in. At the top, we handle an edge case where the user passes in an empty query, thus we prompt the user to type a real query.  
```python
    feedback_container.clear()
    """Function processes LLM invoke on a seperate thread since NGUI runs on the main one."""
    user_input = input_box.value
    model_type = drop_down.value

    if user_input is None or user_input == "":
        await streamer("Please enter in a query first.", "text")
        return
```
Afterwards, we render a *spinner* element to the user in order to let them know we have successfully receive their prompt. The first backend call to the 
LLMs we make is to *get_sects* which is a function that we use to determine which sections from the database to retrieve, i.e, if the user asks about **art** classes, only retrieve the **art** classes. Afterwards, checking the current model selection the user has toggled and call the appropriate async 
function for each model. We have a hardcoded base prompt which we then also concatenate the user's input query in addition to the data we have loaded in. 
Once the async calls are generated, we pass in the appropriate objects and text to *streamer* in order to render information to the user. 
```python
    spinner.visible = True
    await streamer("Please wait while your response is being generated.", "text")
    loaded_data = await get_sects(user_input)
    prompt = "Answer the following prompt from the perspective of a college instructor whose aim is to maximize \
    student enrollment for courses with the given data. If the given user prompt is irrelevant to the previous instruction, write out\
    the following string, 'Please enter in a relevant query.'" + user_input + "Data: " + str(loaded_data)
    if model_type == "gemini":
        response = await client_gemini.aio.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
            )
        await streamer(response.text, "gemini")
    else:
        response = await client_ollama.chat(model="gpt-oss:120b-cloud",
                                 messages=[{'role': 'user', 'content': prompt}], stream=True)
        await streamer(response, "ollama")
    spinner.visible = False
```
At the end we take the user's prompt, LLM generated text, the current time, and llm model—uploading the data into the *chat_history* table in the database. Finally, we ask the user for their feedback on the accuracy and quality of the response.
```python
    spinner.visible = True
    await streamer("Please wait while your response is being generated.", "text")
    loaded_data = await get_sects(user_input)
    prompt = "Answer the following prompt from the perspective of a college instructor whose aim is to maximize \
    student enrollment for courses with the given data. If the given user prompt is irrelevant to the previous instruction, write out\
    the following string, 'Please enter in a relevant query.'" + user_input + "Data: " + str(loaded_data)
    if model_type == "gemini":
        response = await client_gemini.aio.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
            )
        await streamer(response.text, "gemini")
    else:
        response = await client_ollama.chat(model="gpt-oss:120b-cloud",
                                 messages=[{'role': 'user', 'content': prompt}], stream=True)
        await streamer(response, "ollama")
    spinner.visible = False


    # Take the current current generated content and upload to database.
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    handle_feedback(None, timestamp, user_input, llm_md.content, model_type)
    show_feedback(timestamp, user_input, llm_md.content)
    return None
```

### get_sects():
*get_sects* is a utility function called within *handler* in order to narrow down the list of courses to load from our database. For the time being, we 
also have a hardcoded limit of 1000 rows in order to make sure we are within the token limit of our LLM model.
```python
async def get_sects(user_input: str):
    prompt = f"""
    Based on the following user prompt, and the attached list of subjects, return the subject that matches the user's prompt
    the most. Generate only the subject name, no extra text.
    User prompt:{user_input}
    Subjects:{cab_subjs}
    """
    response = await client_gemini.aio.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
        )
    sects = cab_sects[response.text]
    return sects[0:1000]

```
### handle_feedback():
*handle_feedback* is the main function in our application responsible for interacting with the *chronos* database. We make a call to *handle_feedback* at the end of each *handler* call, where we upload the user's prompt as the *user_input* parameter, the *response* from the LLM, the current *timestamp* and by default we upload a NONE value for the rating_value until the user gives a rating. We then insert all these variables into the *chat_history* table within the database.
```python
def handle_feedback(rating_value: int, timestamp, user_input, response):
    crsr.execute("""
        INSERT INTO chat_history (timestamp, user_input, response, feedback, session_id)
        VALUES (?, ?, ?, ?, ?)
    """, (timestamp, user_input, response, rating_value, session_id))
    conn.commit()

```
### download():
*download* is the function within the history section that is called whenever the user wishes to download their conversation logs. If the user has 
no logs currently available within the current session, then we simply notify the user, otherwise they will be prompted to download a .txt with all of the stored records from *chronos.db* that have the current *session_id*.
```python
def download() -> None:
    crsr.execute(
        f"select * from chat_history where session_id = ?", (session_id,))
    dwn_list = crsr.fetchall()
    if not dwn_list:
        ui.notify("Currently no history within this session.",
                  color="red-10", timeout=1000)
        return None
    content = str(dwn_list)
    ui.download.content(content, "chat_history.txt")
    return None
```
### update_entries():
*update_entries* is called whenever the user gives feedback after the text generation from the LLM has finished. When the user gives feedback, we locate
the original row which the current feedback corresponds to, in this case, we use the timestamp as the key to access the record, then we update 
said record with the new the feedback value, which was previously None.
```python
def update_entries(timestamp: str, feedback: int) -> None:
    crsr.execute("""
    update chat_history set feedback = ? where timestamp = ?
    """, (feedback, timestamp,))
    conn.commit()
    with feedback_container:
        with ui.column().classes("items-center justify-center"):
            ui.icon("check_circle").classes(
                "text-green-500 text-5xl mb-0").style("animation: fade 0.8s ease-in")
            ui.markdown(
                f"**Thank you for your {feedback}-star rating!**"
            ).classes("text-center text-[1.05rem] text-green-400")
            ui.timer(5.0, lambda: feedback_container.clear(), once=True)

    return None
```
<center><h2> Functions for Front-End </h2></center>

### copy():
*copy* inserts the content of *llm_md* into the user's clipboard.
```python
def copy() -> None:
    """Copies the current Markdown response to clipboard."""
    pyperclip.copy(llm_md.content)
    ui.notify("Content Copied to Clipboard.", color="red-10", timeout=1)
```
### clear():
*clear* resets the *llmd_md* element's markdown text to default startup message.
```python
def clear() -> None:
    """Function resets the markdown text displayed to the user."""
    llm_md.set_content(
        "<center><h3> Hello, please enter in your prompt. <h3><center>")
    return None
```
### generate():
*generate* acts as a source-view for the previous prompts and outputs the user has had during the current session. We access the current logs using the
*session_id* as the key for the rows and then format all the rows into an organized, sequential manner for the user. 
```python
def generate():  # fix: only displays chat history if user gives feedback
    """Displaying chat history for current session"""
    hist_container_2.clear()

    crsr.execute("""
        SELECT timestamp, user_input, response, feedback
        FROM chat_history
        WHERE session_id = ?
        ORDER BY timestamp DESC
    """, (session_id,))
    rows = crsr.fetchall()

    if not rows:
        with hist_container_2.classes('absolute top-28 left-10 m-4'):
            ui.label("Currently no chat history for this session.").classes(
                f"{text_color()} text-center")
        return None

    with hist_container_2.classes('absolute top-35 left-10 w-[90%] max-h-[80vh] overflow-auto'):
        ui.label("Chat History").classes(
            f"text-xl font-semibold mb-4 {text_color()}"
        )
        for i, (timestamp, inp, out, feedback) in enumerate(rows, 1):
            with ui.card().classes("w-full my-2 p-4").style("animation: fade 0.5s ease-in;"):
                ui.markdown(f"**{i}. {timestamp}** {
                            feedback if feedback is not None else 'No rating'}").classes(f"mb-2 {text_color()}")
                ui.markdown(
                    f"**Prompt:** {inp}").classes(f"mb-2 {text_color()}")
                ui.markdown(f"**Response:**\n\n{out}").classes(text_color())
```
### streamer():
*streamer* is function that takes an *input* variable, which can either be a string or an Ollama chat generator. We note that we must specify what the
type of input is by whether *llm_prompt* is set to *True* or *False*, in which case, it is a string. *streamer()* simply iterates over the charactes in a string in a loop and then appends them to the *llm_md* ui element, achieving a streaming animation by calling await on *asyncio.sleep()*.
```python
async def streamer(input, llm_prompt: bool) -> None:
    """
    Function streams text to main markdown element, llm_md.
    @input can either be a string or an Ollama Chat Generator, and if llm_prompt is passed in as true, 
    will generate text from Ollama.
    @llm_prompt specifies whether if input is a string or llm_prompt
    """
    response_text = ""
    if not llm_prompt:
        response_text = "<center><h3>"
        for char in input:
            response_text += char
            llm_md.set_content(response_text)
            await asyncio.sleep(0.02)
        return None
    async for byte in input:
        response_text += byte["message"]["content"]
        llm_md.set_content(response_text)
        await asyncio.sleep(0.01)
```
### switch_theme():
*switch_theme* simply toggles between light and dark mode for the user. Dark mode by default.
```python
def switch_theme() -> None:
    if switch.value:
        ui.dark_mode(True)
        e_logo.set_source(
            'elogo_dark.png')
    else:
        ui.dark_mode(False)
        e_logo.set_source(
            'elogo_light.png')
    return None
```
### text_color():
A simple ternary function to determine the text-color within certain ui elements.
```python
def text_color():
    return "text-gray-200" if switch.value else "text-gray-800"
```
<center><h1> Dependencies </h1></center>

Chronos requires certain Python libraries, all of which can be found in the [requirements.txt](../requirements.txt) and if you wish to 
interact with the database, install [SQLite](https://sqlite.org/download.html).

</div>
