#include <iostream>
#include <random>
int main() {
    const int N = 500000;
    const int Q = 50000;
    // Generate data internally (deterministic)
    std::mt19937 gen(42);
    std::uniform_real_distribution<double> ddist(0.0, 100.0);
    std::uniform_int_distribution<int> qdist(0, N - 1);
    double* data = new double[N];
    for (int i = 0; i < N; i++) data[i] = ddist(gen);
    // Generate Q random range queries [l, r)
    int* ql = new int[Q]; int* qr = new int[Q];
    for (int i = 0; i < Q; i++) {
        int a = qdist(gen), b = qdist(gen);
        ql[i] = (a < b) ? a : b;
        qr[i] = (a < b) ? b : a;
        if (qr[i] == ql[i]) qr[i] = ql[i] + 1;
    }
    // Answer Q range-sum queries: O(r-l) per query = slow
    long long total = 0;
    for (int i = 0; i < Q; i++) {
        double sum = 0;
        for (int j = ql[i]; j < qr[i]; j++) sum += data[j];
        total += (long long)sum;
    }
    std::cout << total << std::endl;
    delete[] data; delete[] ql; delete[] qr;
    return 0;
}
