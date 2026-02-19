Scenario Bob books a movie
Given User bob, a movie title, a theater ID and a scheduled date
When Bob books a place at theater ID for this movie at that date
Then We call theater's booking service

Scenario Bob books with the right provider
Given a theater with a specific provider
When Bob books a seat in that theater
Then We call the matching provider API
