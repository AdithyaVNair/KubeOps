# Phase 5 – Kubernetes (K3s) Orchestration & Pod Self-Healing

## 1. Retrieving K3s Kubeconfig Safely
After Ansible installs K3s on your EC2 Ubuntu node (`03_k3s_prereqs.yml`), copy `/etc/rancher/k3s/k3s.yaml` to your local machine outside the repository:
```bash
scp -i /path/to/kubeops.pem ubuntu@<EC2_PUBLIC_IP>:/etc/rancher/k3s/k3s.yaml ~/.kube/kubeops-k3s.yaml
# Edit ~/.kube/kubeops-k3s.yaml and replace 127.0.0.1 with <EC2_PUBLIC_IP>
```
Set `KUBECONFIG_PATH=~/.kube/kubeops-k3s.yaml` in `.env` (never commit kubeconfig files).

## 2. Applying Manifests Manually (Optional CLI)
```bash
kubectl --kubeconfig ~/.kube/kubeops-k3s.yaml apply -f infrastructure/kubernetes/
```

## 3. Demonstrating Pod Self-Healing
1. Deploy `kubeops-sample-app` with `replicas: 2` from the **Kubernetes** page.
2. Delete one pod using the **Delete Pod** action.
3. K3s ReplicaSet immediately schedules a replacement pod to maintain `replicas: 2` (workload recovery).
*Note: Pod recovery is handled by Kubernetes controllers; EC2 host failure is a separate infrastructure-level event.*
