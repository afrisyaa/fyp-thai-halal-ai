<?php

namespace Tests\Feature;

use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class DistributorProfileTest extends TestCase
{
    use RefreshDatabase;

    public function test_distributor_can_edit_personal_information(): void
    {
        $user = User::factory()->create([
            'status' => 'distributor',
            'first_name' => 'Amina',
            'last_name' => 'Rahman',
            'phone_number' => '+60111111111',
            'position' => 'Assistant',
        ]);

        $this->actingAs($user)
            ->get(route('distributor.profile'))
            ->assertOk()
            ->assertSee('Personal Information')
            ->assertSee('name="first_name"', false)
            ->assertSee('name="last_name"', false);

        $response = $this->patch(route('distributor.profile.update'), [
            'section' => 'personal',
            'first_name' => 'Amina',
            'last_name' => 'Hassan',
            'phone_number' => '+60123456789',
            'email' => 'amina.hassan@example.com',
            'position' => 'Director',
        ]);

        $response->assertRedirect(route('distributor.profile'));
        $response->assertSessionHas('status');

        $user->refresh();
        $this->assertSame('Amina', $user->first_name);
        $this->assertSame('Hassan', $user->last_name);
        $this->assertSame('Amina Hassan', $user->name);
        $this->assertSame('+60123456789', $user->phone_number);
        $this->assertSame('amina.hassan@example.com', $user->email);
        $this->assertSame('Director', $user->position);
    }

    public function test_only_distributors_can_update_distributor_profile(): void
    {
        $staff = User::factory()->create(['status' => 'staff']);

        $this->actingAs($staff)
            ->patch(route('distributor.profile.update'), [
                'section' => 'personal',
                'first_name' => 'Staff',
                'last_name' => 'Member',
                'email' => $staff->email,
            ])
            ->assertForbidden();
    }

    public function test_distributor_can_edit_company_information(): void
    {
        $user = User::factory()->create([
            'status' => 'distributor',
            'company_name' => 'Old Company',
            'company_address' => 'Old Address',
            'business_reg' => 'OLD-123',
        ]);

        $this->actingAs($user)
            ->get(route('distributor.profile'))
            ->assertOk()
            ->assertSee('Company Information')
            ->assertSee('name="company_name"', false)
            ->assertSee('name="company_address"', false)
            ->assertSee('name="business_reg"', false);

        $response = $this->patch(route('distributor.profile.update'), [
            'section' => 'company',
            'company_name' => 'New Company',
            'company_address' => 'New Address',
            'business_reg' => 'NEW-456',
        ]);

        $response->assertRedirect(route('distributor.profile'));
        $response->assertSessionHas('status', 'Company information updated successfully.');

        $user->refresh();
        $this->assertSame('New Company', $user->company_name);
        $this->assertSame('New Address', $user->company_address);
        $this->assertSame('NEW-456', $user->business_reg);
    }
}
