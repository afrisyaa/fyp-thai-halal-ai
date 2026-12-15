<?php

namespace App\Http\Controllers;

use Illuminate\Http\RedirectResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Validator;
use Illuminate\Validation\ValidationException;

class AdminReviewController extends Controller
{
    public function import(Request $request): RedirectResponse
    {
        abort_unless($request->user()->status === 'admin', 403);

        $validated = $request->validate([
            'dataset' => ['required', 'file', 'mimes:csv,txt', 'max:51200'],
        ]);

        $path = $validated['dataset']->getRealPath();
        $contents = file_get_contents($path);
        if ($contents === false) {
            abort(500, 'The CSV file could not be opened.');
        }

        $sourceEncoding = mb_check_encoding($contents, 'UTF-8') ? 'UTF-8' : 'Windows-1252';
        unset($contents);

        $handle = fopen($path, 'rb');
        if ($handle === false) {
            abort(500, 'The CSV file could not be opened.');
        }

        $decodeText = static fn ($value): string => $sourceEncoding === 'UTF-8'
            ? (string) $value
            : mb_convert_encoding((string) $value, 'UTF-8', 'Windows-1252');

        try {
            $header = fgetcsv($handle, null, ',', '"', '');
            if ($header === false) {
                throw ValidationException::withMessages([
                    'dataset' => 'The CSV file is empty.',
                ]);
            }

            $header[0] = ltrim((string) $header[0], "\xEF\xBB\xBF");
            $header = array_map(static fn ($column) => strtolower(trim($decodeText($column))), $header);
            if ($header !== ['id', 'rating', 'review content', 'like count', 'category']) {
                throw ValidationException::withMessages([
                    'dataset' => 'The CSV header must be exactly: ID, Rating, Review Content, Like Count, Category.',
                ]);
            }

            $importedCount = DB::transaction(function () use ($handle, $decodeText): int {
                DB::table('reviews')->delete();

                $batch = [];
                $lineNumber = 1;
                $rowCount = 0;

                while (($columns = fgetcsv($handle, null, ',', '"', '')) !== false) {
                    $lineNumber++;

                    if ($columns === [null] || (count($columns) === 1 && trim((string) $columns[0]) === '')) {
                        continue;
                    }

                    if (count($columns) !== 5) {
                        throw ValidationException::withMessages([
                            'dataset' => "CSV row {$lineNumber} must contain exactly five columns.",
                        ]);
                    }

                    $row = [
                        'id' => trim($decodeText($columns[0])),
                        'rating' => trim($decodeText($columns[1])),
                        'review_content' => trim($decodeText($columns[2])),
                        'like_count' => trim($decodeText($columns[3])),
                        'category' => trim($decodeText($columns[4])),
                    ];

                    $validator = Validator::make($row, [
                        'id' => ['required', 'string', 'max:10'],
                        'rating' => ['required', 'string', 'max:10'],
                        'review_content' => ['required', 'string', 'max:1000'],
                        'like_count' => ['required', 'string', 'max:20'],
                        'category' => ['required', 'string', 'max:255'],
                    ]);

                    if ($validator->fails()) {
                        throw ValidationException::withMessages([
                            'dataset' => "CSV row {$lineNumber}: " . $validator->errors()->first(),
                        ]);
                    }

                    $batch[] = $row;
                    $rowCount++;

                    if (count($batch) === 500) {
                        DB::table('reviews')->insert($batch);
                        $batch = [];
                    }
                }

                if ($rowCount === 0) {
                    throw ValidationException::withMessages([
                        'dataset' => 'The CSV file must contain at least one data row.',
                    ]);
                }

                if ($batch !== []) {
                    DB::table('reviews')->insert($batch);
                }

                return $rowCount;
            });
        } finally {
            fclose($handle);
        }

        return redirect()
            ->route('admin.dataset-reviews')
            ->with('status', "Successfully replaced the reviews dataset with {$importedCount} entries.");
    }
}