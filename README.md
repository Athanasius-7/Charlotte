# Updates:
<details>
<summary><b> November 2 - Update 1.4: </b></summary>

- Added a copy button that copies generated markdown to clipboard.
- Changed *asyncio* event-loop policy uvloop for more efficient async calls, since [uvloop](https://github.com/MagicStack/uvloop) is implemented in Cython.

```python
# Button.
copy_btn = ui.button("Copy", color="#8b0000",
                    on_click=lambda: copy(), icon="content_copy")

# Function.
def copy() -> None:
    pyperclip.copy(llm_md.content)
    ui.notify("Content Copied to Clipboard.", timeout=1)
```

</details>

<details>
<summary><b>  November 2 - Update 1.3: </b></summary>

- Created new local db, *chrono.db*, in order to store our cleaned data. 
- Read and write utilities are all done through SQLite.
- Any database implementations can be added to the [vault.py](./src/dev/vault.py) script, where at the moment there is only the setup code for *chronos.db* and template code for reading in from hartnell data in the future.
- Noticeable performance increase on the execution of the [chronos.py](./src/dev/chronos.py) as using SQLite to load in data is more efficient and robust.
### Vault Code Overview:
```python
conn = sqlite3.connect("chronos.db")
crsr = conn.cursor()
"""
Don't execute the following code as the database already contains cabrillo clean data, 
however you can reuse the code for making new tables such as hartnell or history.
"""
# crsr.execute("""CREATE TABLE cabrillo (TERM, SECTION_NAME, DESCRIPTION,
#             AVAIL_SEATS, ENROLLMENTS,CAPACITY,WAITLIST,MODALITY1,
#             M1_DAYSOFTHEWEEK,M1_DATESTART,M1_DATEEND,M1_CLASSTIMESTART,
#             M1_CLASSTIMEEND,M1_CLASSLOCATIONS,M1_INSTRUCTOR,SCRAPE_DT);""")
crsr.execute("Select * from cabrillo")
# Print top row, matches top row in csv.
print(crsr.fetchone())

```

### Changes in Chronos:
```python
# Connect to local SQLite DB
conn = sqlite3.connect("chronos.db")
# Instantiate cursor object to run queries.
crsr = conn.cursor()
# Select all rows from chronos db.
crsr.execute("Select * from cabrillo")
# Load in top 600.
loaded_data = crsr.fetchmany(600)
```
- At the initialization of the script, we no longer load in the pickled binary previously, instead just reading in from our local *chronos.db* database.
- Another benefit of SQLite is we can change our data selection efficiently as you can simply pass in a different query to *crsr.execute(query)*
- Olivia will be using *chronos.db* to store user feedback, prompts, llm ouput, data-time, and more in a seperate table within *chronos.db*

</details>

<details>
<summary><b>  November 1 - Update 1.2: </b></summary>

- New Switch for Dark Mode, which allows the user to configure the theme of the application.

```python
# UI Element
dm_btn = ui.switch("Dark Mode", on_change=lambda: d_mode())
# Function
def d_mode():
    if dm_btn.value:
        ui.dark_mode(True)
        e_logo.set_source(
            'elogo_dark.png').classes('absolute top-5 left-0 w-1/4').style("animation: fade 2s")
    else:
        ui.dark_mode(False)
        e_logo.set_source(
            'elogo_light.png').classes('absolute top-5 left-0 w-1/4').style("animation: fade 2s")
    return None
```

</details>

<details>
<summary><b>  November 1 - Update 1.1: </b></summary>

- New Function *streamer()*
```python
async def streamer(input, llm_prompt: bool) -> None:
    response_text = ""
    if not llm_prompt:
        response_text = "<center><h3>"
        for char in input:
            response_text += char
            llm_md.set_content(response_text)
            await asyncio.sleep(0.01)
        return None
    async for byte in input:
        response_text += byte["message"]["content"]
        llm_md.set_content(response_text)
        await asyncio.sleep(0.01)
```
---
*streamer* is an async function with a return type of None that is used to stream text to the main markdown outputted to the user. Two types of input can be passed in to *streamer()*, a string or an ollama ChatResponse generator, which we then iterate over in streamer.
- Updated the page title to **Chronos** for application on execution and changed the favicon to the following:
<br>
![](./src/dev/elogo_favicon.png)
</details>

---

# Future Implementations:
- Imran -> Further developing *streamer()* and *handler()* in order to make sure they are stable and keep running tests to check for edge cases.
- Imran -> Implement the *download()* function, prompting the user to download a .txt file with all of their prompts and generated texts in an organized manner.
- Olivia -> Implement the *history()* function, using SQLite to create a local DB that contains relevant data in regards to given prompts, an example header row being **prompt|output|dt|feedback|...etc**
---
# Resources:
- History Function, need local DB for data storage: [SQLite Introduction](https://gist.github.com/jtrive84/38faee556a5106c4be9c38635f3ec2e5)
