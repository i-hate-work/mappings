# Start-Done: December 9, 2026 - December 9. 2026
# Goal: Automate mapping procedures for the new standardized .mk(n) mapping file system.
# We are no longer hard-coding anything here.


def mappings(mk_version, DIP_count, input_num):

    # must be a file inside this dictionary
    filename = f"MK{mk_version}_{DIP_count}"
    # map filename -> number of sockets (n) to split DEV into
    SPLIT_CONFIG = {
        "MK1_32": 8,
        "MK1_64": 4,
        "MK2_32": 4,
        "MK2_64": 3,
    }

    n = SPLIT_CONFIG[filename]

    # read the file and output as a single line
    with open(filename, "r", encoding="utf-8") as f:
        tokens = [
            item
            for line in f
            if line.strip()
            for cell in line.strip().split("\t")
            for item in cell.split()
        ]

    paired_vectors = [tokens[i: i + 2] for i in range(0, len(tokens) - 1, 2)]

    # split paired_vectors into n sections
    base_chunk = len(paired_vectors) // n
    parts = []

    for idx in range(n):
        start = idx * base_chunk
        # Last slice takes any remainder so no items are dropped when len % n != 0
        end = None if idx == n - 1 else (idx + 1) * base_chunk
        parts.append(paired_vectors[start:end])

    # determine if the input number is odd or even
    is_even = (input_num % 2 == 0)

    # master list to hold all  processed parts when combining back
    all_parts_combined = []

    # run the trimming, odd-shift, and DEV1.X renumbering on each of the (n) parts
    for part_idx, current_part in enumerate(parts, start=1):

        # divide the current part into two
        mid = len(current_part) // 2
        first_half = current_part[:mid]
        latter_half = current_part[mid:]

        # repeat the deleting process until the number of rows is equal to input
        while (len(first_half) + len(latter_half)) > input_num:

            # delete the first row of the latter half first
            if latter_half:
                latter_half.pop(0)

            # check if the new total row count = input number
            current_total_rows = len(first_half) + len(latter_half)

            # if not, delete the last row of the first half
            if current_total_rows > input_num and first_half:
                first_half.pop(-1)

        # odd number input: move last row of first half to the end
        if not is_even and first_half:
            special_row = first_half.pop(-1)
            final_combined_list = first_half + latter_half + [special_row]
        # even case: simply combine the lists
        else:
            final_combined_list = first_half + latter_half

        # replace the integer after the period of DEV1.1 with sequential numbers 
        # start at 1 and end at the input_num
        for i in range(len(final_combined_list)):
            dev_prefix = final_combined_list[i][1].split('.')[0]

            final_combined_list[i][1] = f"{dev_prefix}.{i + 1}"

        # combine this part into the single master list
        all_parts_combined.extend(final_combined_list)

    # now output the final list as a .txt file
    # if even, name it input_num.txt. If odd, name it (input_num - 1)+1.txt
    if is_even:
        output_filename = f"{input_num}_MK{mk_version}_{DIP_count}.txt"
    else:
        output_filename = f"{input_num - 1}+1_MK{mk_version}_{DIP_count}.txt"
    
    # fix out the output file
    max_len = max((len(str(row[0])) for row in all_parts_combined), default=0)
    with open(output_filename, "w", encoding="utf-8", newline="\n") as out_f:
        lines_out = [f"{str(row[0]):<{max_len}}\t{row[1]}" for row in all_parts_combined]
        out_f.write("\n".join(lines_out))

    return all_parts_combined, input_num


# ask for the details
tester  = input("Which MK_ tester? (1 or 2): ")
count  = int(input("Max pin count per socket? (32 or 64): "))
map_count = int(input("Enter the number to map to: "))

mappings(tester, count, map_count)