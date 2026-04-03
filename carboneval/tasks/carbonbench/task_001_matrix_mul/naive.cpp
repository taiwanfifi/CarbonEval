#include <iostream>
#include <vector>
#include <random>
#include <iomanip>
int main() {
    const int N = 500;
    // Generate data internally (deterministic)
    std::mt19937 gen(42);
    std::uniform_real_distribution<double> dist(0.0, 1.0);
    std::vector<std::vector<double>> A(N, std::vector<double>(N));
    std::vector<std::vector<double>> B(N, std::vector<double>(N));
    for (int i = 0; i < N; i++)
        for (int j = 0; j < N; j++) {
            A[i][j] = dist(gen);
            B[i][j] = dist(gen);
        }
    // Naive: vector<vector>, i-j-k loop order (cache-unfriendly)
    std::vector<std::vector<double>> C(N, std::vector<double>(N, 0.0));
    for (int i = 0; i < N; i++)
        for (int j = 0; j < N; j++)
            for (int k = 0; k < N; k++)
                C[i][j] += A[i][k] * B[k][j];
    // Output: checksum
    double checksum = 0.0;
    for (int i = 0; i < N; i++)
        for (int j = 0; j < N; j++)
            checksum += C[i][j];
    std::cout << std::fixed << std::setprecision(6) << checksum << std::endl;
    return 0;
}
