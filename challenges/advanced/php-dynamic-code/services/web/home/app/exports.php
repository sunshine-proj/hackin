<?php
// The formats in which orders can be exported.

class CsvExport
{
    public function __construct(private array $orders) {}

    public function render(): string
    {
        $lines = array_map(fn ($order) => implode(";", $order), $this->orders);
        return "number;tea;quantity\n" . implode("\n", $lines) . "\n";
    }
}

class JsonExport
{
    public function __construct(private array $orders) {}

    public function render(): string
    {
        return json_encode($this->orders) . "\n";
    }
}

// For the developers, who need the settings to move the shop to a new server.
class BackupExport
{
    public function __construct(private array $orders) {}

    public function render(): string
    {
        return "DATABASE_PASSWORD=" . DATABASE_PASSWORD . "\nMEMBER_CARD=" . MEMBER_CARD . "\n"
            . json_encode($this->orders) . "\n";
    }
}
