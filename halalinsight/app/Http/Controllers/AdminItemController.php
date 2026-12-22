<?php

namespace App\Http\Controllers;

use Illuminate\Http\RedirectResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Validator;
use Illuminate\Validation\ValidationException;

class AdminItemController extends Controller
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
            if ($header !== ['id', 'product title', 'brand name', 'ingredients', 'rating score', 'total reviews', 'seller id', 'category path', 'current price', 'currency', 'location']) {
                throw ValidationException::withMessages([
                    'dataset' => 'The CSV header must be exactly: ID, Product Title, Brand Name, Ingredients, Rating Score, Total Reviews, Seller ID, Category Path, Current Price, Currency, Location.',
                ]);
            }

            $importedCount = DB::transaction(function () use ($handle, $decodeText): int {
                DB::table('items')->delete();

                $batch = [];
                $lineNumber = 1;
                $rowCount = 0;

                while (($columns = fgetcsv($handle, null, ',', '"', '')) !== false) {
                    $lineNumber++;

                    if ($columns === [null] || (count($columns) === 1 && trim((string) $columns[0]) === '')) {
                        continue;
                    }

                    if (count($columns) !== 11) {
                        throw ValidationException::withMessages([
                            'dataset' => "CSV row {$lineNumber} must contain exactly eleven columns.",
                        ]);
                    }

                    $row = [
                        'id' => trim($decodeText($columns[0])),
                        'product_title' => trim($decodeText($columns[1])),
                        'brand_name' => trim($decodeText($columns[2])),
                        'ingredients' => trim($decodeText($columns[3])),
                        'rating_score' => trim($decodeText($columns[4])),
                        'total_reviews' => trim($decodeText($columns[5])),
                        'seller_id' => trim($decodeText($columns[6])),
                        'category_path' => trim($decodeText($columns[7])),
                        'current_price' => trim($decodeText($columns[8])),
                        'currency' => trim($decodeText($columns[9])),
                        'location' => trim($decodeText($columns[10])),
                    ];

                    $validator = Validator::make($row, [
                        'id' => ['required', 'string', 'max:10'],
                        'product_title' => ['required', 'string', 'max:1000'],
                        'brand_name' => ['required', 'string', 'max:255'],
                        'ingredients' => ['required', 'string', 'max:5000'],
                        'rating_score' => ['required', 'numeric'],
                        'total_reviews' => ['required', 'integer'],
                        'seller_id' => ['required', 'string', 'max:1000'],
                        'category_path' => ['required', 'string', 'max:255'],
                        'current_price' => ['required', 'numeric'],
                        'currency' => ['required', 'string', 'max:3'],
                        'location' => ['required', 'string', 'max:255'],
                    ]);

                    if ($validator->fails()) {
                        throw ValidationException::withMessages([
                            'dataset' => "CSV row {$lineNumber}: " . $validator->errors()->first(),
                        ]);
                    }

                    $batch[] = $row;
                    $rowCount++;

                    if (count($batch) === 500) {
                        DB::table('items')->insert($batch);
                        $batch = [];
                    }
                }

                if ($rowCount === 0) {
                    throw ValidationException::withMessages([
                        'dataset' => 'The CSV file must contain at least one data row.',
                    ]);
                }

                if ($batch !== []) {
                    DB::table('items')->insert($batch);
                }

                return $rowCount;
            });
        } finally {
            fclose($handle);
        }

        return redirect()
            ->route('admin.dataset-items')
            ->with('status', "Successfully replaced the items dataset with {$importedCount} entries.");
    }
}