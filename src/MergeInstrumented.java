public class MergeInstrumented {

    public static class Stats {
        public long cmp = 0;
        public long acc = 0;
        public long merges = 0;
        public long inserts = 0;
    }

    public static Stats demPhepToan(Comparable[] a, int cutoff) {
        Stats st = new Stats();
        Comparable[] aux = new Comparable[a.length];
        sort(a, aux, 0, a.length - 1, cutoff, st);
        return st;
    }

    private static void sort(Comparable[] a, Comparable[] aux, int lo, int hi, int cutoff, Stats st) {
        if (hi <= lo + cutoff - 1) {
            if (cutoff > 1) {
                st.inserts++;
                insertionSort(a, lo, hi, st);
            }
            return;
        }
        int mid = lo + (hi - lo) / 2;
        sort(a, aux, lo, mid, cutoff, st);
        sort(a, aux, mid + 1, hi, cutoff, st);
        merge(a, aux, lo, mid, hi, st);
    }

    private static void merge(Comparable[] a, Comparable[] aux, int lo, int mid, int hi, Stats st) {
        st.merges++;
        for (int k = lo; k <= hi; k++) {
            aux[k] = a[k];
            st.acc += 2;
        }

        int i = lo, j = mid + 1;
        for (int k = lo; k <= hi; k++) {
            if (i > mid) {
                a[k] = aux[j++];
                st.acc += 2;
            } else if (j > hi) {
                a[k] = aux[i++];
                st.acc += 2;
            } else {
                st.cmp++;
                st.acc += 2;
                if (less(aux[j], aux[i])) {
                    a[k] = aux[j++];
                    st.acc += 2;
                } else {
                    a[k] = aux[i++];
                    st.acc += 2;
                }
            }
        }
    }

    private static void insertionSort(Comparable[] a, int lo, int hi, Stats st) {
        for (int i = lo; i <= hi; i++) {
            for (int j = i; j > lo; j--) {
                st.cmp++;
                st.acc += 2;
                if (less(a[j], a[j - 1])) {
                    exch(a, j, j - 1);
                    st.acc += 4;
                } else {
                    break;
                }
            }
        }
    }

    private static boolean less(Comparable v, Comparable w) {
        return v.compareTo(w) < 0;
    }

    private static void exch(Comparable[] a, int i, int j) {
        Comparable swap = a[i];
        a[i] = a[j];
        a[j] = swap;
    }
}
