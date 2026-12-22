<?php

namespace Tests\Feature;

use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Http\UploadedFile;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Schema;
use Illuminate\Database\Schema\Blueprint;
use Tests\TestCase;

class AdminEcodeImportTest extends TestCase
{
    use RefreshDatabase;

    protected function setUp(): void
    {
        parent::setUp();

        Schema::create('ecodes', function (Blueprint $table): void {
            $table->id();
            $table->string('ecode');
            $table->string('name');
            $table->string('status');
        });
    }

    public function test_admin_can_replace_ecodes_from_a_csv_file(): void
    {
        $admin = User::factory()->create(['status' => 'admin']);
        DB::table('ecodes')->insert([
            'ecode' => 'OLD',
            'name' => 'Old entry',
            'status' => 'Active',
        ]);
        $csv = UploadedFile::fake()->createWithContent(
            'ecodes.csv',
            "ecode,name,status\nE100,\"Preservative, example\",Active\nE200,Coloring,Inactive\n"
        );

        $this->actingAs($admin)
            ->post(route('admin.dataset-ecode.import'), ['dataset' => $csv])
            ->assertRedirect(route('admin.dataset-ecode'))
            ->assertSessionHas('status', 'Successfully replaced the e-code dataset with 2 entries.');

        $this->assertDatabaseCount('ecodes', 2);
        $this->assertDatabaseHas('ecodes', [
            'ecode' => 'E100',
            'name' => 'Preservative, example',
            'status' => 'Active',
        ]);
        $this->assertDatabaseHas('ecodes', [
            'ecode' => 'E200',
            'name' => 'Coloring',
            'status' => 'Inactive',
        ]);
        $this->assertDatabaseMissing('ecodes', ['ecode' => 'OLD']);

        $this->actingAs($admin)
            ->get(route('admin.dataset-ecode'))
            ->assertOk()
            ->assertSee('E100')
            ->assertSee('Preservative, example')
            ->assertSee(route('admin.dataset-ecode.import'), false);
    }

    public function test_admin_dashboard_displays_the_ecode_count(): void
    {
        $admin = User::factory()->create(['status' => 'admin']);
        DB::table('ecodes')->insert([
            ['ecode' => 'E100', 'name' => 'First', 'status' => 'Active'],
            ['ecode' => 'E200', 'name' => 'Second', 'status' => 'Inactive'],
        ]);

        $this->actingAs($admin)
            ->get(route('admin.dashboard'))
            ->assertOk()
            ->assertSee('<h2>2</h2>', false);
    }

    public function test_invalid_csv_does_not_replace_existing_ecodes(): void
    {
        $admin = User::factory()->create(['status' => 'admin']);
        DB::table('ecodes')->insert([
            'ecode' => 'OLD',
            'name' => 'Old entry',
            'status' => 'Active',
        ]);
        $csv = UploadedFile::fake()->createWithContent(
            'ecodes.csv',
            "ecode,name,status\nE100,Valid,Active\nE200,,Inactive\n"
        );

        $this->actingAs($admin)
            ->from(route('admin.dataset-ecode'))
            ->post(route('admin.dataset-ecode.import'), ['dataset' => $csv])
            ->assertRedirect(route('admin.dataset-ecode'))
            ->assertSessionHasErrors('dataset');

        $this->assertDatabaseCount('ecodes', 1);
        $this->assertDatabaseHas('ecodes', ['ecode' => 'OLD']);
    }

    public function test_non_admin_cannot_import_ecodes(): void
    {
        $staff = User::factory()->create(['status' => 'staff']);

        $this->actingAs($staff)
            ->post(route('admin.dataset-ecode.import'), [
                'dataset' => UploadedFile::fake()->createWithContent('ecodes.csv', "ecode,name,status\nE1,Name,Active\n"),
            ])
            ->assertForbidden();

        $this->assertDatabaseCount('ecodes', 0);
    }
}
