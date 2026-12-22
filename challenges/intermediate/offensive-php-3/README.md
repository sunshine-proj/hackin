## Scenario
A tea shop accepts pictures of tea. The upload checks the type that the browser declares, and keeps the file name that was sent.

## Your task
1. Upload a PHP file with the declared type `image/png`, for example `curl -F 'picture=@code.php;type=image/png' http://127.0.0.1:8080/upload`. Submit the review tag in the answer as the flag of the first objective.
2. Request the uploaded file, so that the server runs it. Let the file require `/srv/private/config.php` and print `RECEIPT_KEY`. Submit the key that the run shows as the flag of the second objective.
3. Read the list at `/uploads`, and submit the scanner note in it as the flag of the third objective.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A check on a file type must look at the file, not only at what the sender says. A folder that the web server runs files from must not take uploads.
