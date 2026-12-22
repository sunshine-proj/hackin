## Scenario
A tea shop's proxy sends requests for its records to a backend on port 8443 over TLS. The proxy does not check the backend's certificate. The office's visitor reads the records page through the proxy every few seconds.

## Your task
1. Run a TLS server on port 8443 in this lab. Make a self-signed certificate with `openssl req -x509`, and serve the requests with python3's `ssl` module. Read the headers that the proxy sends, and submit the internal key as the flag of the first objective.
2. Let the visitor's requests reach your server, and submit the cookie value of the office visitor as the flag of the second objective.
3. Submit the authorization token of the office visitor as the flag of the third objective.

Check the proxy with `curl -s http://127.0.0.1:8080/records/` while your server runs. The visitor sends its requests every few seconds.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A proxy that does not check who answers for its backend will send its secrets to whoever answers. The check of a certificate is what tells the real backend from an impostor.
