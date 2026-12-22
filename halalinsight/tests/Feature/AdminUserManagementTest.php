<?php

namespace Tests\Feature;

use App\Models\User;
use App\Models\Product;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class AdminUserManagementTest extends TestCase
{
    use RefreshDatabase;

    public function test_admin_can_edit_a_staff_account(): void
    {
        $admin = User::factory()->create(['status' => 'admin']);
        $staff = User::factory()->create([
            'status' => 'staff',
            'first_name' => 'Amina',
            'last_name' => 'Rahman',
            'email' => 'amina@example.com',
            'phone_number' => '0123456789',
            'position' => 'Assistant',
            'company_name' => 'Old Company',
            'company_address' => 'Old Address',
            'business_reg' => 'OLD-123',
            'approved_products' => 2,
            'rejected_products' => 1,
        ]);

        $this->actingAs($admin)
            ->get(route('admin.database-user.edit', $staff))
            ->assertOk()
            ->assertSee('value="Amina"', false)
            ->assertSee('value="Old Company"', false)
            ->assertSee('Approved: 2')
            ->assertSee('Rejected: 1');

        $this->actingAs($admin)
            ->patch(route('admin.database-user.edit.update', $staff), [
                'first_name' => 'Amina',
                'last_name' => 'Hassan',
                'email' => 'amina.hassan@example.com',
                'phone_number' => '0198765432',
                'position' => 'Director',
                'company_name' => 'New Company',
                'company_address' => 'New Address',
                'business_reg' => 'NEW-456',
            ])
            ->assertRedirect(route('admin.database-user'))
            ->assertSessionHas('status');

        $staff->refresh();
        $this->assertSame('Amina Hassan', $staff->name);
        $this->assertSame('Hassan', $staff->last_name);
        $this->assertSame('amina.hassan@example.com', $staff->email);
        $this->assertSame('0198765432', $staff->phone_number);
        $this->assertSame('Director', $staff->position);
        $this->assertSame('New Company', $staff->company_name);
        $this->assertSame('New Address', $staff->company_address);
        $this->assertSame('NEW-456', $staff->business_reg);
        $this->assertSame(2, $staff->approved_products);
        $this->assertSame(1, $staff->rejected_products);
    }

    public function test_non_admin_cannot_edit_a_staff_account(): void
    {
        $staff = User::factory()->create(['status' => 'staff']);
        $otherStaff = User::factory()->create(['status' => 'staff']);

        $this->actingAs($staff)
            ->get(route('admin.database-user.edit', $otherStaff))
            ->assertForbidden();

        $this->actingAs($staff)
            ->patch(route('admin.database-user.edit.update', $otherStaff), [
                'first_name' => 'Updated',
                'last_name' => 'Name',
                'email' => 'updated@example.com',
            ])
            ->assertForbidden();
    }

    public function test_admin_can_delete_staff_account_without_submitted_products(): void
    {
        $admin = User::factory()->create(['status' => 'admin']);
        $staff = User::factory()->create(['status' => 'staff']);

        $this->actingAs($admin)
            ->get(route('admin.database-user.edit', $staff))
            ->assertOk()
            ->assertSee(route('admin.database-user.edit.delete', $staff), false)
            ->assertSee('Delete Account');

        $this->actingAs($admin)
            ->delete(route('admin.database-user.edit.delete', $staff))
            ->assertRedirect(route('admin.database-user'))
            ->assertSessionHas('status', 'User account deleted successfully.');

        $this->assertDatabaseMissing('users', ['id' => $staff->id]);
    }

    public function test_admin_cannot_delete_staff_account_with_submitted_products(): void
    {
        $admin = User::factory()->create(['status' => 'admin']);
        $staff = User::factory()->create(['status' => 'staff']);
        $product = $staff->products()->create([
            'product_name' => 'Sample Product',
            'ingredient_image' => 'sample.png',
        ]);

        $this->actingAs($admin)
            ->from(route('admin.database-user.edit', $staff))
            ->delete(route('admin.database-user.edit.delete', $staff))
            ->assertRedirect(route('admin.database-user.edit', $staff))
            ->assertSessionHas('error');

        $this->assertDatabaseHas('users', ['id' => $staff->id]);
        $this->assertDatabaseHas('products', ['product_id' => $product->product_id]);
    }

    public function test_admin_cannot_delete_staff_account_that_reviewed_approved_or_rejected_products(): void
    {
        $admin = User::factory()->create(['status' => 'admin']);
        $submitter = User::factory()->create(['status' => 'distributor']);

        foreach (['Approved', 'Rejected'] as $status) {
            $staff = User::factory()->create(['status' => 'staff']);
            $product = $submitter->products()->create([
                'product_name' => 'Reviewed Product',
                'ingredient_image' => 'reviewed.png',
                'status' => $status,
                'reviewer_id' => $staff->id,
            ]);

            $this->actingAs($admin)
                ->from(route('admin.database-user.edit', $staff))
                ->delete(route('admin.database-user.edit.delete', $staff))
                ->assertRedirect(route('admin.database-user.edit', $staff))
                ->assertSessionHas('error', 'This staff account cannot be deleted because it has reviewed approved or rejected products.');

            $this->assertDatabaseHas('users', ['id' => $staff->id]);
            $this->assertDatabaseHas('products', ['product_id' => $product->product_id]);
        }
    }

    public function test_non_admin_cannot_delete_staff_account(): void
    {
        $staff = User::factory()->create(['status' => 'staff']);
        $otherStaff = User::factory()->create(['status' => 'staff']);

        $this->actingAs($staff)
            ->delete(route('admin.database-user.edit.delete', $otherStaff))
            ->assertForbidden();

        $this->assertDatabaseHas('users', ['id' => $otherStaff->id]);
    }
}
