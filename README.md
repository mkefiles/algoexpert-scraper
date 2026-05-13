# AlgoExpert Scraper

**The following is for Educational Purposes only as such the extracted data / content is NOT included in the repository.**

## Project

### Goal

To scrape the _prompt_, _test scenarios_ and _solutions_ for each of the challenges.

### Outcome

The following languages were successfully scraped:

- C++
- C#
- Go
- Java
- Kotlin
- Python
- Swift
- TypeScript

Also, the walk-through video, for each language, was downloaded (**note ::** this used the Video DownloadHelper plugin for Firefox / Brave as I was not aware of a manner for doing so through automation).

### Process

1. Retrieve the names and links for all challenges (using _Web Scraper_ plugin for Firefox)
2. Format step-one output in CSV file (the _question-links.csv_ file):

```csv
Category,Category-Order,Challenge,Challenge-Order,Challenge-Link
Arrays,1,Two-Number-Sum,1,https://www.algoexpert.io/questions/two-number-sum
```

3. Log into AlgoExpert account
4. Retrieve cookies (using _EditThisCookie_ plugin for Firefox)
5. Save the copied cookies to _cookies.json_ file (located in _src_ sub-directory)
6. Update all instances of `"sameSite"` to `"Lax"`
7. Download the necessary _geckodriver_ (**note ::** this is required for Selenium)
8. Review _main.py_ to ensure all applicable `TODO` comments are addressed
9. Run _main.py_

### Potential Enhancements

If I were to do this again, I would likely seek to make the following improvements:

- Split code into functions (for a cleaner _main.py_)
- Use Pydantic (to experiment with the supposedly better type-system)
- Implement "feature-flags" (to turn on/off certain functionality)
- Add any CSS Selectors / XPaths to an ENV file (to clean up the code)

### Takeways

- The use of `logging` for debugging / output is **way** better than `print()` debugging
  - This includes the ability to leverage different levels of logging
- The use of custom foldable regions, in the editor, improves D.X.
- The use of _types_ helps make functions more understandable
- The ability to use login cookies removes the need to build out Selenium steps
- The use of Pandas makes working with external files easier / cleaner

## Good-to-Knows

### Miscellaneous Call-Outs

- The _bulk_cleanup.py_ script was used to run a post-scraping directory cleanup
- There are scattered `TODO` comments that should be looked through **before** running the script

### Script-Specific Call-Outs

#### Changing the Coding Language

The logic to change the coding language was _originally_ implemented, however it was later removed because I realized that once the language is changed on one challenge, AlgoExpert keeps that language across all subsequent challenges. Given that, I found it easier to just log in **manually**, before initializing the scraper, to select the desired language.

#### Full-Scrape vs Solutions-Scrape

The _main.py_ (as uploaded 05/13/2025) has lines 210 ~ 226 commented out. This is because the same script is used both to complete an initial (and thorough) "full scraping" for the default programming language. Then all subsequent runs are "solutions scrapings" for the language specified at the top.

This is due to the fact that, when I initially laid out the logic for the app, I only planned on scraping the _prompt_, the _test cases_ and the _solution_ (for Java). It was only after that I realized I could make a minor tweak and take all other coding languages, given that the chances that I only ever use Java would be slim.