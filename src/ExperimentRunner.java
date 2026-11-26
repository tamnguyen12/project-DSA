import java.io.BufferedReader;
import java.io.BufferedWriter;
import java.io.FileReader;
import java.io.FileWriter;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.Random;

public class ExperimentRunner {

    private static final int[] CUTOFFS = {
        1, 2, 3, 4, 5, 6, 7, 8, 9, 10,
        11, 12, 13, 14, 15, 16, 18, 20, 24, 28, 32, 40, 50
    };

    private static final String[] LOAI_MANG = {
        "random", "sorted", "reverse", "nearly_sorted", "duplicates"
    };

    public static void main(String[] args) throws IOException {
        Path resDir = Paths.get("results");
        Files.createDirectories(resDir);

        System.out.println("[1/3] Warming up JVM JIT...");
        warmup();

        System.out.println("[2/3] Running timing experiments...");
        Path timingCsv = resDir.resolve("timing_results.csv");
        try (BufferedWriter out = new BufferedWriter(new FileWriter(timingCsv.toFile()))) {
            out.write("size,distribution,cutoff,trial,time_ms\n");
            runBench(10000, 30, true, out);
            runBench(100000, 20, true, out);
            runBench(1000000, 10, false, out);
        }

        System.out.println("[3/3] Collecting operation counts...");
        Path countsCsv = resDir.resolve("operation_counts.csv");
        try (BufferedWriter out = new BufferedWriter(new FileWriter(countsCsv.toFile()))) {
            out.write("size,distribution,cutoff,compares,array_accesses,merge_calls,insertion_calls\n");
            for (String loai : LOAI_MANG) {
                Integer[] base = docDuLieu("data/" + loai + "_100000.txt", 100000);
                for (int cutoff : CUTOFFS) {
                    Integer[] copy = Arrays.copyOf(base, base.length);
                    MergeInstrumented.Stats st = MergeInstrumented.demPhepToan(copy, cutoff);
                    if (!Insertion.isSorted(copy)) {
                        throw new AssertionError("Sort failed: " + loai + " cutoff=" + cutoff);
                    }
                    out.write(String.format("%d,%s,%d,%d,%d,%d,%d\n",
                        100000, loai, cutoff, st.cmp, st.acc, st.merges, st.inserts));
                }
            }
        }

        System.out.println("Done! Results saved to results/");
    }

    private static void warmup() {
        Random rd = new Random(42);
        Integer[] base = new Integer[20000];
        for (int i = 0; i < base.length; i++) {
            base[i] = rd.nextInt(1000000);
        }
        for (int r = 0; r < 10; r++) {
            for (int cutoff : new int[]{1, 7, 10, 16, 32}) {
                Integer[] copy = Arrays.copyOf(base, base.length);
                Merge.CUTOFF = cutoff;
                Merge.sort(copy);
                if (!Insertion.isSorted(copy)) {
                    throw new AssertionError("Warmup failed");
                }
            }
        }
    }

    private static void runBench(int n, int trials, boolean fromFile, BufferedWriter out) throws IOException {
        Random rd = new Random(12345L + n);
        for (String loai : LOAI_MANG) {
            Integer[] base = fromFile
                ? docDuLieu("data/" + loai + "_" + n + ".txt", n)
                : taoMang(n, loai, 2026L);

            System.out.printf("  Running N=%d, dist=%s (%d trials x %d cutoffs)...%n",
                n, loai, trials, CUTOFFS.length);

            List<Integer> listCutoff = new ArrayList<>();
            for (int c : CUTOFFS) listCutoff.add(c);

            for (int t = 1; t <= trials; t++) {
                Collections.shuffle(listCutoff, rd);
                for (int cutoff : listCutoff) {
                    Integer[] copy = Arrays.copyOf(base, base.length);
                    Merge.CUTOFF = cutoff;
                    long t1 = System.nanoTime();
                    Merge.sort(copy);
                    long dt = System.nanoTime() - t1;

                    if (!Insertion.isSorted(copy)) {
                        throw new AssertionError("Sort failed: N=" + n + " dist=" + loai + " cutoff=" + cutoff);
                    }
                    double ms = dt / 1_000_000.0;
                    out.write(String.format(java.util.Locale.US, "%d,%s,%d,%d,%.4f\n",
                        n, loai, cutoff, t, ms));
                }
            }
        }
    }

    private static Integer[] docDuLieu(String path, int expectedN) throws IOException {
        Integer[] arr = new Integer[expectedN];
        try (BufferedReader br = new BufferedReader(new FileReader(path))) {
            String line;
            int idx = 0;
            while ((line = br.readLine()) != null && idx < expectedN) {
                line = line.trim();
                if (!line.isEmpty()) {
                    arr[idx++] = Integer.parseInt(line);
                }
            }
            if (idx != expectedN) {
                throw new IOException("Expected " + expectedN + " items in " + path + ", got " + idx);
            }
        }
        return arr;
    }

    private static Integer[] taoMang(int n, String loai, long seed) {
        Random rd = new Random(seed);
        Integer[] arr = new Integer[n];
        switch (loai) {
            case "random":
                for (int i = 0; i < n; i++) arr[i] = rd.nextInt(n * 10);
                break;
            case "sorted":
                for (int i = 0; i < n; i++) arr[i] = i;
                break;
            case "reverse":
                for (int i = 0; i < n; i++) arr[i] = n - i;
                break;
            case "nearly_sorted":
                for (int i = 0; i < n; i++) arr[i] = i;
                int swaps = Math.max(1, n / 100);
                for (int s = 0; s < swaps; s++) {
                    int i = rd.nextInt(n);
                    int j = Math.max(0, Math.min(n - 1, i + rd.nextInt(21) - 10));
                    Integer tmp = arr[i];
                    arr[i] = arr[j];
                    arr[j] = tmp;
                }
                break;
            case "duplicates":
                for (int i = 0; i < n; i++) arr[i] = rd.nextInt(20);
                break;
            default:
                throw new IllegalArgumentException("Unknown distribution: " + loai);
        }
        return arr;
    }
}
