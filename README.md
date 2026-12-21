# write_emls

Generate one `.eml` file per row of a recipient table,
obtained by rendering HTML content with placeholders.
The output is a folder of `.eml` files for a sender to deliver.
A **mailing** is one such batch.

## Install

```
gh repo clone rogard/write_emls
cd write_emls
pipenv install
```

Dependencies and the Python version are pinned in `Pipfile` and
`Pipfile.lock`. To install exactly the locked versions, use `pipenv sync`.
Update `pyproject.toml` manually as needed.

## Working folder

Required setup:

```
/path/to/working
├── config.toml
├── content.html
├── recipients.csv
└── out/
```

**`config.toml`**:

```toml
from    = "theteam@domain.ext"
subject = "An update"
html    = "content.html" # HTML body with {plh-<name>} placeholders
recipients   = "recipients.csv" # CSV with a header row
out_dir = "out" # must already exist
to_column          = "address"
placeholder_shape = '{{plh-{name}}}'
```

Relative paths resolve against the folder containing `config.toml`.
Use single quotes for `placeholder_format` (a TOML literal string).

**`recipients.csv`** has a header row. One column holds the recipient address
(`to_column`). Every other column is a placeholder value, keyed by its
header name:

```
org,title,first,last,address
Smith LLC,Director,John,Smith,john.smith@domain.ext
Jones Inc,President,Jane,Jones,jane.jones@domain.ext
```

**`content.html`** uses the placeholder format, e.g. `{plh-first}`:

```html
<!DOCTYPE html>
<html>
<body>
<p>Attn. : {plh-org}, {plh-title}, {plh-first}, {plh-last}</p>
<p>Dear Sir/Madam,</p>
    <p>I'm reaching out for a brief update at <a href="https://domain.com/update">this link</a>.</p>
    <p>Sincerely,<br><br>
      The Team.
</p>
</body>
</html>
 ```

## Usage

From the install folder:

```python
export install_dir=$PWD
```

In the same session, from the working folder:
```
$install_dir/write_emls.sh ./config.toml
```

Output is one `$eml_dir/<address>.eml` per row, with `@` and `.` in the
address replaced by `_at_` and `_`. Each file has a plain-text part (derived
from the HTML) and an HTML part.

```python
out
├── jane_jones_at_domain_ext.eml
└── john_smith_at_domain_ext.eml
```

## Behavior

- A placeholder in the subject or HTML with no matching CSV column raises
`KeyError`. Extra columns are ignored.
- Values are HTML-escaped in the HTML part, not in the subject or text part.
- The recipient column is found by name, not by position.
- An existing `.eml` of the same name raises `FileExistsError`. A missing
`out_dir` raises `FileNotFoundError`. Nothing is overwritten.
- Files written before a failure stay in `out_dir`. Clear it before rerunning.

## Sample eml

**`./out/john_smith_at_domain_ext.eml`**
```
From: theteam@domain.ext
To: john.smith@domain.ext
Subject: An update
MIME-Version: 1.0
Content-Type: multipart/alternative;
 boundary="===============8649339086297099041=="

--===============8649339086297099041==
Content-Type: text/plain; charset="utf-8"
Content-Transfer-Encoding: 7bit

Attn. : Smith LLC, Director, John, Smith

Dear Sir/Madam,

I'm reaching out for a brief update at [this link](https://domain.com/update).

Sincerely,  
  
The Team. 

--===============8649339086297099041==
Content-Type: text/html; charset="utf-8"
Content-Transfer-Encoding: quoted-printable
MIME-Version: 1.0

<!DOCTYPE html>
<html>
<body>
<p>Attn. : Smith LLC, Director, John, Smith</p>
<p>Dear Sir/Madam,</p>
    <p>I'm reaching out for a brief update at <a href=3D"https://domain.com/u=
pdate">this link</a>.</p>
    <p>Sincerely,<br><br>
      The Team.
</p>
</body>
</html>

--===============8649339086297099041==--
```
