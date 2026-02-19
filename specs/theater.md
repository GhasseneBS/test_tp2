Scenario: Create a theater
Given a company user
When user sends address + theater name
Then a theater is created

Scenario: Declare a screening
Given a company user and a theater
When user sends movie title and a date
Then a screening is created
