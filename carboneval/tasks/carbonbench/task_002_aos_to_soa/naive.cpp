#include <iostream>
#include <cmath>
#include <random>

struct Particle {
    double x, y, z;      // position
    double vx, vy, vz;   // velocity
    double mass;
    double charge;
    char padding[64];     // simulate real-world bloated struct (128 bytes total)
};

int main() {
    const int N = 1000000;
    const int STEPS = 100;
    const double DT = 0.001;
    // Generate data internally (deterministic)
    std::mt19937 gen(42);
    std::uniform_real_distribution<double> dist(-1.0, 1.0);
    Particle* particles = new Particle[N];
    for (int i = 0; i < N; i++) {
        particles[i].x = dist(gen); particles[i].y = dist(gen); particles[i].z = dist(gen);
        particles[i].vx = dist(gen); particles[i].vy = dist(gen); particles[i].vz = dist(gen);
        particles[i].mass = 1.0; particles[i].charge = 1.0;
    }
    // Update positions: x += vx * dt (for each step)
    for (int s = 0; s < STEPS; s++) {
        for (int i = 0; i < N; i++) {
            particles[i].x += particles[i].vx * DT;
            particles[i].y += particles[i].vy * DT;
            particles[i].z += particles[i].vz * DT;
        }
    }
    // Output checksum
    double sum_x = 0, sum_y = 0, sum_z = 0;
    for (int i = 0; i < N; i++) {
        sum_x += particles[i].x;
        sum_y += particles[i].y;
        sum_z += particles[i].z;
    }
    std::cout << std::fixed;
    std::cout.precision(6);
    std::cout << sum_x << " " << sum_y << " " << sum_z << std::endl;
    delete[] particles;
    return 0;
}
