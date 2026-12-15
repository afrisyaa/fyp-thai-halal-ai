<?php

namespace App\Http\Controllers;

use Illuminate\Http\RedirectResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Validator;
use Illuminate\Validation\ValidationException;

class AdminHalalController extends Controller
{
    public function import(Request $request): RedirectResponse
    {
        abort_unless($request->user()->status === 'admin', 403);

        $validated = $request->validate([
            'dataset' => ['required', 'file', 'mimes:csv,txt', 'max:51200'],
        ]);

        $handle = fopen($validated['dataset']->getRealPath(), 'rb');
        if ($handle === false) {
            abort(500, 'The CSV file could not be opened.');
        }

        try {
            $header = fgetcsv($handle, null, ',', '"', '');
            if ($header === false) {
                throw ValidationException::withMessages([
                    'dataset' => 'The CSV file is empty.',
                ]);
            }

            $header[0] = ltrim((string) $header[0], "\xEF\xBB\xBF");
            $header = array_map(static fn ($column) => strtolower(trim((string) $column)), $header);
            if ($header !== ['id', 'name', 'label']) {
                throw ValidationException::withMessages([
                    'dataset' => 'The CSV header must be exactly: id, name, label.',
                ]);
            }

            $importedCount = DB::transaction(function () use ($handle): int {
                DB::table('halal')->delete();

                $batch = [];
                $lineNumber = 1;
                $rowCount = 0;

                while (($columns = fgetcsv($handle, null, ',', '"', '')) !== false) {
                    $lineNumber++;

                    if ($columns === [null] || (count($columns) === 1 && trim((string) $columns[0]) === '')) {
                        continue;
                    }

                    if (count($columns) !== 3) {
                        throw ValidationException::withMessages([
                            'dataset' => "CSV row {$lineNumber} must contain exactly three columns.",
                        ]);
                    }

                    $row = [
                        'id' => trim((string) $columns[0]),
                        'name' => trim((string) $columns[1]),
                        'label' => trim((string) $columns[2]),
                    ];

                    $validator = Validator::make($row, [
                        'id' => ['required', 'string', 'max:10'],
                        'name' => ['required', 'string', 'max:3072'],
                        'label' => ['required', 'string', 'max:255'],
                    ]);

                    if ($validator->fails()) {
                        throw ValidationException::withMessages([
                            'dataset' => "CSV row {$lineNumber}: " . $validator->errors()->first(),
                        ]);
                    }

                    $batch[] = $row;
                    $rowCount++;

                    if (count($batch) === 500) {
                        DB::table('halal')->insert($batch);
                        $batch = [];
                    }
                }

                if ($rowCount === 0) {
                    throw ValidationException::withMessages([
                        'dataset' => 'The CSV file must contain at least one data row.',
                    ]);
                }

                if ($batch !== []) {
                    DB::table('halal')->insert($batch);
                }

                return $rowCount;
            });
        } finally {
            fclose($handle);
        }

        return redirect()
            ->route('admin.dataset-halal')
            ->with('status', "Successfully replaced the halal dataset with {$importedCount} entries.");
    }
}
