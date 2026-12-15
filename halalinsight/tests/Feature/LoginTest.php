<?php

namespace Tests\Feature;

use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class LoginTest extends TestCase
{
    use RefreshDatabase;

    public function test_distributor_can_sign_in_and_is_redirected_to_the_dashboard(): void
    {
        $user = User::factory()->create([
            'email' => 'distributor@example.com',
            'password' => 'secret-password',
            'status' => 'distributor',
        ]);

        $response = $this->post(route('login.store'), [
            'email' => 'distributor@example.com',
            'password' => 'secret-password',
        ]);

        $response->assertRedirect(route('distributor.dashboard'));
        $this->assertAuthenticatedAs($user);
    }

    public function test_staff_can_sign_in_and_is_redirected_to_the_staff_dashboard(): void
    {
        $user = User::factory()->create([
            'email' => 'staff@example.com',
            'password' => 'secret-password',
            'status' => 'staff',
        ]);

        $response = $this->post(route('login.store'), [
            'email' => 'staff@example.com',
            'password' => 'secret-password',
        ]);

        $response->assertRedirect(route('staff.dashboard'));
        $this->assertAuthenticatedAs($user);

        $this->get(route('staff.dashboard'))->assertOk();
    }

    public function test_user_with_unsupported_status_cannot_sign_in(): void
    {
        User::factory()->create([
            'email' => 'other@example.com',
            'password' => 'secret-password',
            'status' => 'other',
        ]);

        $response = $this->from(route('login'))->post(route('login.store'), [
            'email' => 'other@example.com',
            'password' => 'secret-password',
        ]);

        $response->assertRedirect(route('login'));
        $response->assertSessionHasErrors('email');
        $this->assertGuest();
    }

    public function test_guest_is_redirected_to_sign_in_from_the_distributor_dashboard(): void
    {
        $this->get(route('distributor.dashboard'))
            ->assertRedirect(route('login'));
    }

    public function test_guest_is_redirected_to_sign_in_from_the_staff_dashboard(): void
    {
        $this->get(route('staff.dashboard'))
            ->assertRedirect(route('login'));
    }

    public function test_staff_can_log_out_from_the_staff_layout(): void
    {
        $user = User::factory()->create(['status' => 'staff']);

        $this->actingAs($user)
            ->get(route('staff.dashboard'))
            ->assertOk()
            ->assertSee('action="'.route('logout').'"', false)
            ->assertSee('name="_token"', false);

        $this->post(route('logout'))
            ->assertRedirect(route('login'));

        $this->assertGuest();
        $this->get(route('staff.dashboard'))->assertRedirect(route('login'));
    }

    public function test_distributor_can_log_out_from_the_distributor_layout(): void
    {
        $user = User::factory()->create(['status' => 'distributor']);

        $this->actingAs($user)
            ->get(route('distributor.dashboard'))
            ->assertOk()
            ->assertSee('action="'.route('logout').'"', false)
            ->assertSee('name="_token"', false);

        $this->post(route('logout'))
            ->assertRedirect(route('login'));

        $this->assertGuest();
        $this->get(route('distributor.dashboard'))->assertRedirect(route('login'));
    }

    public function test_non_staff_user_cannot_access_the_staff_dashboard(): void
    {
        $user = User::factory()->create([
            'status' => 'distributor',
        ]);

        $this->actingAs($user)
            ->get(route('staff.dashboard'))
            ->assertForbidden();
    }
}
