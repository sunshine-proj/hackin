<?php
// Every page includes this file. It needs no change.
$db = new PDO("sqlite:/home/player/members.sqlite");
$db->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
$db->setAttribute(PDO::ATTR_DEFAULT_FETCH_MODE, PDO::FETCH_ASSOC);

/** A report that saves itself when it is no longer used. */
class Report
{
    public $file;
    public $text;

    public function __destruct()
    {
        file_put_contents($this->file, $this->text);
    }
}

/** End the request with an error. */
function stop(int $status, string $message): never
{
    http_response_code($status);
    exit("<p>" . htmlspecialchars($message) . "</p>\n");
}

/** Return the row of the member who has signed in, or end the request. */
function signed_in_member(PDO $db): array
{
    $statement = $db->prepare("SELECT * FROM members WHERE name = ?");
    $statement->execute([$_SESSION["name"] ?? ""]);
    return $statement->fetch() ?: stop(401, "Sign in first");
}
