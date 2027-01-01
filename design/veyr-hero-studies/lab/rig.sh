set -eu
export HF_HUB_ENABLE_HF_TRANSFER=0 WANDB_MODE=disabled OMP_NUM_THREADS=5
source u311/bin/activate
cd unirig
mkdir -p results
for m in "$@"; do
    bash launch/inference/generate_skeleton.sh --input "examples/$m.glb" --output "results/${m}_skeleton.fbx" --seed 417
    test -s "results/${m}_skeleton.fbx"
    bash launch/inference/generate_skin.sh --input "results/${m}_skeleton.fbx" --output "results/${m}_skin.fbx" --seed 417
    test -s "results/${m}_skin.fbx"
    bash launch/inference/merge.sh --source "results/${m}_skin.fbx" --target "examples/$m.glb" --output "results/${m}_rigged.glb"
    test -s "results/${m}_rigged.glb"
    ls -lh results/$m*
done
